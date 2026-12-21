#!/usr/bin/env python3
"""Step 4: the public crop set, built only from crops a person approved (OUT/review_decisions.json).

For each approved crop: a 128-px thumbnail of Qwen's box (re-encoded, no metadata) under a new random file name, its
category, THINGS-27 domain, Qwen format and age bin. No frame, video, child, time or position in the frame is
written. Layouts: DINOv3 embeddings of the crops (ViT-B/16 LVD-1689M, pooled output, as in Methods), L2-normalized,
z-scored, PCA to 50 dimensions, then t-SNE and UMAP (positions carry no metric meaning).

  CUDA_VISIBLE_DEVICES=7 <home>/venvs/qwen/bin/python build_public_crops.py
Writes site/crops/*.jpg and site/data/crops.json (public once deployed).
"""
from __future__ import annotations

import json
import secrets
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = Path("<repo>/qwen_explorer_public")
SITE = HERE / "site"
DINO_MODEL = "facebook/dinov3-vitb16-pretrain-lvd1689m"
EDGE = 128


PREVIEW = "--preview" in sys.argv     # all screened crops, NOT hand-reviewed: written to the private folder only


def approved() -> pd.DataFrame:
    s = pd.read_csv(OUT / "screen.csv")
    s = s[s.keep_auto]
    if PREVIEW:
        print(f"PREVIEW: {len(s):,} screened crops, not reviewed by a person; private output only")
        return s.copy()
    f = OUT / "review_decisions.json"
    if not f.exists():
        sys.exit(f"no {f}: run make_review.py, review every crop, and save the decisions there first")
    d = json.load(open(f))
    if not d.get("reviewer"):
        sys.exit("review_decisions.json has no reviewer name")
    missing = set(s.item_id) - set(d["decisions"])
    if missing:
        sys.exit(f"{len(missing)} screened crops have no review decision; review them first")
    extra = set(d.get("approved_categories_without_tick", []))     # cleared by the reviewer in writing (see "note")
    cat = dict(zip(s.item_id, s.category))
    ok = {k for k, v in d["decisions"].items() if v == "approve" or (v == "unreviewed" and cat.get(k) in extra)}   # "unreviewed" (category not ticked) is never published
    n_un = sum(v == "unreviewed" for v in d["decisions"].values())
    if n_un:
        print(f"note: {n_un:,} crops in categories not marked reviewed are left out")
    a = s[s.item_id.isin(ok)].copy()
    print(f"reviewer {d['reviewer']} ({d['date'][:10]}): {len(a):,} approved of {len(s):,} screened")
    return a


def embed(paths) -> np.ndarray:
    import torch
    from transformers import AutoImageProcessor, AutoModel
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    proc = AutoImageProcessor.from_pretrained(DINO_MODEL)
    m = AutoModel.from_pretrained(DINO_MODEL, dtype=torch.bfloat16, attn_implementation="sdpa").to(dev).eval()
    out = []
    with torch.no_grad():
        for s in range(0, len(paths), 128):
            ims = [Image.open(p).convert("RGB") for p in paths[s:s + 128]]
            x = {k: v.to(dev) for k, v in proc(images=ims, return_tensors="pt").items()}
            out.append(m(**x).pooler_output.float().cpu().numpy())
    return np.concatenate(out)


def layouts(E: np.ndarray, seed=0):
    from sklearn.decomposition import PCA
    from sklearn.manifold import TSNE
    X = E / np.linalg.norm(E, axis=1, keepdims=True)
    X = (X - X.mean(0)) / (X.std(0) + 1e-8)
    P = PCA(50, random_state=seed).fit_transform(X)
    lay = {"tsne": TSNE(2, perplexity=30, init="pca", random_state=seed).fit_transform(P)}
    try:
        import umap
        lay["umap"] = umap.UMAP(n_neighbors=15, min_dist=0.1, random_state=seed).fit_transform(P)
    except ImportError:
        print("umap-learn not installed: t-SNE only")
    for k, v in lay.items():                          # scale to [0, 1]
        v = v - v.min(0); lay[k] = v / v.max(0)
    lay["_pca50"] = P / np.abs(P).max()                # for the page's "re-embed selected" (in-browser t-SNE)
    return lay


def main():
    sys.path.insert(0, str(HERE.parent))
    global SITE
    a = approved().reset_index(drop=True)
    if PREVIEW:                                    # private copy of the page; never the deployable site/
        prev = OUT / "site_preview"
        if prev.exists():
            shutil.rmtree(prev)
        shutil.copytree(SITE, prev, ignore=shutil.ignore_patterns("crops", "crops.json"))
        html = (prev / "index.html").read_text().replace("<body>", '<body><div style="background:#b00;color:#fff;padding:8px 24px;font-weight:600">'
               "PREVIEW: crops not yet reviewed by a person. Not for deployment.</div>", 1)
        (prev / "index.html").write_text(html)
        SITE = prev
    cats = json.load(open(SITE / "data" / "categories.json"))
    dom = {c["name"]: c["domain"] for c in cats}
    full = [OUT / "full" / f"{i}.jpg" for i in a.item_id]
    cache = OUT / "dinov3_crops.npz"                 # embeddings of every screened crop (GPU env); layouts need sklearn
    if cache.exists():
        z = np.load(cache, allow_pickle=True); pos = {k: i for i, k in enumerate(z["ids"])}
        if all(i in pos for i in a.item_id):
            E = z["emb"][[pos[i] for i in a.item_id]]
        else:
            cache.unlink(); return main()
    else:
        s = pd.read_csv(OUT / "screen.csv"); s = s[s.keep_auto]
        Eall = embed([OUT / "full" / f"{i}.jpg" for i in s.item_id])
        np.savez(cache, ids=s.item_id.values, emb=Eall)
        try:
            import sklearn  # noqa: F401
        except ImportError:
            sys.exit(f"embeddings saved to {cache}; now rerun with a Python that has scikit-learn "
                     "(python build_public_crops.py ...)")
        pos = {k: i for i, k in enumerate(s.item_id)}; E = Eall[[pos[i] for i in a.item_id]]
    L = layouts(E)
    PCA50 = L.pop("_pca50")
    d = SITE / "crops"
    if d.exists():
        shutil.rmtree(d)                              # start empty: nothing left over from an earlier build
    d.mkdir(parents=True)
    rows = []
    fmt = {"drawing": "picture", "photo": "picture"}
    for i, r in a.iterrows():
        name = secrets.token_hex(6)
        im = Image.open(full[i]).convert("RGB"); im.thumbnail((EDGE, EDGE), Image.LANCZOS)
        im = Image.frombytes(im.mode, im.size, im.tobytes())   # fresh image: drops the source JPEG comment (encoder tag) and any info
        im.save(d / f"{name}.jpg", quality=85)       # re-encoded by PIL: no EXIF, comment or other metadata
        rows.append(dict(id=name, category=r.category, domain=dom.get(r.category, "other"),
                         format=fmt.get(r.qwen_format, r.qwen_format), age_bin=r.age_bin,
                         **{k: [round(float(L[k][i, 0]), 4), round(float(L[k][i, 1]), 4)] for k in L},
                         _f=[round(float(v), 3) for v in PCA50[i]]))
    rng = np.random.default_rng()
    rows = [rows[j] for j in rng.permutation(len(rows))]   # file order carries no information
    feats = [r.pop("_f") for r in rows]                       # same order as crops.json
    json.dump(dict(crops=rows, layouts=list(L)), open(SITE / "data" / "crops.json", "w"), separators=(",", ":"))
    json.dump(dict(pca50=feats), open(SITE / "data" / "features.json", "w"), separators=(",", ":"))
    print(f"{len(rows):,} crops, {a.category.nunique()} categories -> {d}")


if __name__ == "__main__":
    main()
