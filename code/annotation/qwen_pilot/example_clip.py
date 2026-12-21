#!/usr/bin/env python3
"""Qwen3.8-27B on one example video, at the manuscript's settings, with boxes and labels drawn on every frame.

Pass 1 = the full 2025.2 run (run_fullrun.sh): setup B (detect_open_format: open label + format + box), native
bbox_2d prompt, 30-box cap, temperature 1.0 / top_p 0.8 / top_k 20, MTP 3, thinking off, seed 0, long side 910 px.
Then as in the analyses: repeat boxes dropped (same label, IoU > 0.7 with an earlier box), and generic labels
(toy, animal, ...) renamed by the second pass of qwen_generic_crops.py (same crop, prompt and greedy decoding),
following make_renamed_index.py (kept when the answer is "unclear" / "none" / empty / generic again).
Deviation: label normalization for the generic check is the light version (articles, depiction prefixes such as
"toy" / "stuffed", plural -s), because WordNet is not readable in the qwen env; it only decides which boxes get
the second pass.

Every frame of the video is run (the manuscript used every 5th 1 fps frame), so labels can change from frame to
frame: each frame is an independent sample at temperature 1.0.

  CUDA_VISIBLE_DEVICES=2 <home>/venvs/qwen/bin/python example_clip.py run ../../data/example_clip.mp4
  <home>/venvs/qwen/bin/python example_clip.py render ../../data/example_clip.mp4
Outputs (private): out/private/example_clip/<stem>/ frames/, qwen_pass1.jsonl, qwen_generic.jsonl, boxes.csv,
<stem>_qwen_boxes.mp4
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pandas as pd

HERE = Path(__file__).resolve().parent
OUTROOT = HERE / "out" / "private" / "example_clip"
DEPICT = re.compile(r"^(toy|stuffed|plush|plastic|wooden|rubber|cartoon|picture of|drawing of|photo of|image of|"
                    r"painting of|illustration of) +")
KEEP = {"unclear", "none", ""}


def lite_norm(label: str) -> str:
    lab = re.sub(r"[^a-z\- ]", " ", str(label).lower())
    lab = re.sub(r"^(a|an|the) ", "", re.sub(r"\s+", " ", lab).strip())
    while True:
        core = DEPICT.sub("", lab, count=1)
        if core == lab or not core:
            break
        lab = re.sub(r"^(a|an|the) ", "", core)
    if lab.endswith("s") and lab[:-1] in {"toy", "animal", "character", "figure", "vehicle", "object", "item", "thing"}:
        lab = lab[:-1]
    return lab


def iou(a, b):
    y0, x0 = max(a[0], b[0]), max(a[1], b[1])
    y1, x1 = min(a[2], b[2]), min(a[3], b[3])
    i = max(0, y1 - y0) * max(0, x1 - x0)
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u else 0.0


def extract(video: Path, d: Path) -> list[Path]:
    fr = d / "frames"
    if not fr.exists() or not any(fr.iterdir()):
        fr.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vsync", "0", "-q:v", "2",
                        str(fr / "%05d.jpg")], check=True)
    return sorted(fr.glob("*.jpg"))


def run(args):
    import run_qwen_pilot as rq
    from qwen_generic_crops import GENERIC, PROMPT as GPROMPT, SCHEMA as GSCHEMA, crop_url
    from vllm import SamplingParams
    from vllm.sampling_params import StructuredOutputsParams
    video = Path(args.video).resolve()
    d = OUTROOT / video.stem
    frames = extract(video, d)
    labels, _ = rq.gp.load_vocab()
    task, box, max_obj = "detect_open_format", "native", 30
    prompt = rq.prompt_for(task, labels, box, max_obj)
    sch = rq.schema(task, box, max_obj)
    rq.MAX_PX, rq.MAX_PIXELS = 910, 0
    a = SimpleNamespace(mtp=3, tp=1, max_model_len=16384, gpu_mem=0.90, max_num_seqs=96, enforce_eager=False,
                        temperature=1.0, presence_penalty=None, top_p=None, top_k=None, sampling="greedy",
                        max_tokens=6000)
    llm = rq.make_llm(a)
    sp = rq.sampling_params(a, sch)
    print(f"{len(frames)} frames; sampling {sp}", flush=True)
    p1 = d / "qwen_pass1.jsonl"
    with open(p1, "w") as f:
        for i in range(0, len(frames), 128):
            ch = frames[i:i + 128]
            outs = llm.chat([rq.messages(str(p), prompt, task) for p in ch], sp, use_tqdm=False,
                            chat_template_kwargs={"enable_thinking": False})
            for p, o in zip(ch, outs):
                c = o.outputs[0]
                rec = {"frame": int(p.stem), "frame_path": str(p), "error": None, "raw_model": c.text,
                       "finish": c.finish_reason, "out_tok": len(c.token_ids)}
                try:
                    rec["raw"] = rq.to_gemini(c.text, box)
                except Exception as e:
                    rec["error"] = f"{type(e).__name__}: {str(e)[:200]}"
                f.write(json.dumps(rec) + "\n")
            print(f"  pass 1: {i + len(ch)}/{len(frames)}", flush=True)

    rows = []                                    # qwen_data.objects_table: clip to 0-1000, drop empty and repeat boxes
    for l in open(p1):
        r = json.loads(l)
        if r["error"] is not None:
            continue
        kept = []
        for k, o in enumerate(json.loads(r["raw"]).get("objects", [])):
            b = o.get("box_2d", [])
            if len(b) != 4:
                continue
            y0, x0, y1, x1 = (min(1000, max(0, v)) for v in b)
            if x1 <= x0 or y1 <= y0:
                continue
            lab = str(o.get("label", "")).strip().lower()
            bx = [y0, x0, y1, x1]
            dup = any(kl == lab and iou(bx, kb) > 0.7 for kl, kb in kept)
            if not dup:
                kept.append((lab, bx))
            rows.append(dict(frame=r["frame"], frame_path=r["frame_path"], obj=k, label=lab, format=o.get("format", ""),
                             ymin=y0, xmin=x0, ymax=y1, xmax=x1, dup=dup))
    b = pd.DataFrame(rows)
    b["cat"] = b.label.map(lite_norm)
    g = b[~b.dup & b.cat.isin(GENERIC)]
    gsp = SamplingParams(temperature=0.0, max_tokens=32, seed=0, structured_outputs=StructuredOutputsParams(json=GSCHEMA))
    names = {}
    if len(g):
        msgs = [[{"role": "user", "content": [{"type": "image_url", "image_url": {"url": crop_url(r.frame_path, r.ymin, r.xmin, r.ymax, r.xmax)}},
                                              {"type": "text", "text": GPROMPT.format(label=r.label, format=r.format)}]}]
                for r in g.itertuples()]
        outs = llm.chat(msgs, gsp, use_tqdm=False, chat_template_kwargs={"enable_thinking": False})
        with open(d / "qwen_generic.jsonl", "w") as f:
            for r, o in zip(g.itertuples(), outs):
                try:
                    n = str(json.loads(o.outputs[0].text)["name"]).strip().lower()
                except Exception:
                    n = None
                names[(r.frame, r.obj)] = n
                f.write(json.dumps({"frame": r.frame, "obj": r.obj, "label": r.label, "name": n}) + "\n")
    ren = []
    for r in b.itertuples():
        n = names.get((r.frame, r.obj))
        ren.append(n if n is not None and n not in KEEP and lite_norm(n) not in GENERIC else r.label)
    b["label_renamed"] = ren
    b.to_csv(d / "boxes.csv", index=False)
    print(f"{len(b)} boxes ({(~b.dup).sum()} after repeats); generic pass on {len(g)}, renamed "
          f"{(b.label_renamed != b.label).sum()} -> {d / 'boxes.csv'}", flush=True)


def color(s: str):
    import colorsys, hashlib
    h = int(hashlib.md5(s.encode()).hexdigest()[:6], 16) / 0xFFFFFF
    r, g, bl = colorsys.hsv_to_rgb(h, 0.75, 1.0)
    return (int(bl * 255), int(g * 255), int(r * 255))          # BGR


FORMAT_BGR = {"real": (235, 160, 40), "toy": (0, 150, 255), "drawing": (200, 60, 230),   # blue, orange, magenta,
              "photo": (60, 210, 60), "screen": (0, 230, 255)}                            # green, yellow (BGR)


def render(args):
    import cv2
    video = Path(args.video).resolve()
    d = OUTROOT / video.stem
    b = pd.read_csv(d / "boxes.csv", keep_default_na=False)
    b = b[~b.dup.astype(str).str.lower().eq("true")]
    frames = sorted((d / "frames").glob("*.jpg"))
    by_fmt = args.color_by == "format"
    od = d / ("overlay_format" if by_fmt else "overlay")
    od.mkdir(exist_ok=True)
    by = {f: g for f, g in b.groupby("frame")}
    for p in frames:
        im = cv2.imread(str(p))
        h, w = im.shape[:2]
        t = max(2, round(w / 300))
        fs = w / 1400
        g = by.get(int(p.stem))
        if g is not None:
            g = g.assign(a=(g.ymax - g.ymin) * (g.xmax - g.xmin)).sort_values("a", ascending=False)  # small boxes on top
            for r in g.itertuples():
                x0, y0, x1, y1 = (round(r.xmin / 1000 * w), round(r.ymin / 1000 * h),
                                  round(r.xmax / 1000 * w), round(r.ymax / 1000 * h))
                c = FORMAT_BGR.get(r.format, (200, 200, 200)) if by_fmt else color(lite_norm(r.label_renamed))
                cv2.rectangle(im, (x0, y0), (x1, y1), c, t)
                txt = r.label_renamed if by_fmt else \
                    r.label_renamed + ("" if r.format in ("real", "") or r.format in r.label_renamed.split() else f" ({r.format})")
                (tw, th), bl = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, fs, max(1, t // 2))
                ty = y0 - 4 if y0 - th - bl - 4 > 0 else y0 + th + bl + 4
                tx = min(max(0, x0), max(0, w - tw - 6))
                cv2.rectangle(im, (tx, ty - th - bl), (tx + tw + 6, ty + bl // 2), c, -1)
                cv2.putText(im, txt, (tx + 3, ty - bl // 2), cv2.FONT_HERSHEY_SIMPLEX, fs, (0, 0, 0), max(1, t // 2), cv2.LINE_AA)
        if by_fmt:                                   # legend, top left
            lfs, lt = w / 900, max(2, round(w / 400))
            (_, lh), lb = cv2.getTextSize("Xg", cv2.FONT_HERSHEY_SIMPLEX, lfs, lt)
            row, pad = lh + lb + 14, 14
            lw = max(cv2.getTextSize(f, cv2.FONT_HERSHEY_SIMPLEX, lfs, lt)[0][0] for f in FORMAT_BGR) + row + 3 * pad
            ov = im.copy()
            cv2.rectangle(ov, (10, 10), (10 + lw, 10 + pad + row * len(FORMAT_BGR) + pad // 2), (0, 0, 0), -1)
            im = cv2.addWeighted(ov, 0.6, im, 0.4, 0)
            for i, (f, c) in enumerate(FORMAT_BGR.items()):
                yy = 10 + pad + i * row
                cv2.rectangle(im, (10 + pad, yy), (10 + pad + row - 14, yy + row - 14), c, -1)
                cv2.putText(im, f, (10 + 2 * pad + row - 14, yy + lh), cv2.FONT_HERSHEY_SIMPLEX, lfs, (255, 255, 255), lt, cv2.LINE_AA)
        cv2.imwrite(str(od / p.name), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
    # phone video has a variable frame rate: keep each decoded frame's own timestamp (concat list with durations)
    pts = [float(x) for x in subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "frame=best_effort_timestamp_time",
         "-of", "csv=p=0", str(video)], capture_output=True, text=True, check=True).stdout.split()]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                               capture_output=True, text=True, check=True).stdout)
    assert len(pts) == len(frames), (len(pts), len(frames))
    lst = d / f"{od.name}_concat.txt"
    with open(lst, "w") as f:
        for p, t0, t1 in zip(frames, pts, pts[1:] + [dur]):
            f.write(f"file '{od / p.name}'\nduration {max(t1 - t0, 0.001):.6f}\n")
        f.write(f"file '{od / frames[-1].name}'\n")
    out = d / f"{video.stem}_qwen_boxes{'_by_format' if by_fmt else ''}.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst)]
    if not args.no_audio:
        cmd += ["-i", str(video), "-map", "0:v", "-map", "1:a?", "-c:a", "copy"]
    cmd += ["-vsync", "vfr", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print(f"-> {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["run", "render"])
    ap.add_argument("video")
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--color-by", choices=["category", "format"], default="category",
                    help="box color: one per category (default) or by visual format, with a legend (*_by_format.mp4)")
    a = ap.parse_args()
    run(a) if a.step == "run" else render(a)
