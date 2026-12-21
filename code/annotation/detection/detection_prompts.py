"""Prompts, vocabulary and frame lists for detect_objects.py (Qwen3.8-27B, run locally with vLLM).

Copied verbatim from the pilot module the prompts were first written in (the same prompts were used there to
compare models); only what detect_objects.py uses is kept."""
import json
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent

OD_ROOT = HERE.parents[1]

LABELS_JSON = OD_ROOT / "annotation" / "cvat_cdi_labels.json"

CDI_CSV = OD_ROOT / "data" / "cdi_words.csv"

OUT_DIR = HERE / "out"

MAX_OBJ = 25

SYSTEM = (
    "You annotate egocentric video from a head-mounted camera worn by a young child. "
    "Each image is a crop around one object detected in a video frame."
)

NAME_PROMPT = (
    "Return JSON with:\n"
    '- "cdi_word": the single best word for the main object in the crop, copied exactly '
    'from the list below; "none" only if no word on the list fits.\n'
    '- "open_label": the main object in your own words, as a short lowercase common noun '
    '(e.g. "sippy cup").\n'
    "Word list: {words}"
)

DETECT_SYSTEM = (
    "You annotate egocentric video from a head-mounted camera worn by a young child. "
    "Each image is one video frame."
)

DETECT_PROMPT = (
    "Return JSON with \"objects\": every clearly visible object in the frame whose name is "
    "on the word list below (at most {max_obj}). For each: \"label\", the word copied exactly from the list; \"box_2d\", "
    "[ymin, xmin, ymax, xmax] normalized to 0-1000. Pictures of objects (in books, on "
    "screens, toys) count.\n"
    "Word list: {words}"
)

DETECT_OPEN_PROMPT = (
    "Return JSON with \"objects\": every clearly visible object in the frame (at most {max_obj}). "
    "For each: \"label\", the most precise name for it that people use in everyday life, as a short "
    "lowercase common noun (e.g. \"sippy cup\" rather than \"cup\" or \"container\"); \"box_2d\", "
    "[ymin, xmin, ymax, xmax] normalized to 0-1000. Include body parts, clothing, furniture and parts "
    "of the room. Toys, pictures and screens count: name what they show (e.g. \"toy giraffe\", "
    "\"picture of a dog\"). Label any person just \"person\", without describing them.\n"
)

DETECT_OPEN_NEUTRAL_PROMPT = (
    "Return JSON with \"objects\": every clearly visible object in the frame (at most {max_obj}). "
    "For each: \"label\", the most precise name for it that people use in everyday life, as a short "
    "lowercase name; \"box_2d\", [ymin, xmin, ymax, xmax] normalized to 0-1000. Include body parts, "
    "clothing, furniture and parts of the room. Label any person just \"person\", without describing them.\n"
)

FORMATS = ["real", "toy", "photo", "drawing", "screen"]

DETECT_COMBO_PROMPT = (
    "Return JSON with \"objects\": every clearly visible object in the frame (at most {max_obj}). For each:\n"
    "- \"label\": the most precise name for it that people use in everyday life, as a short lowercase name;\n"
    "- \"cdi_word\": the closest word from the word list below, copied exactly, or \"none\" if no word fits;\n"
    "- \"format\": \"real\" for a real object, \"toy\" for a toy version of something, \"photo\" for a "
    "photograph, \"drawing\" for a drawing, cartoon, painting or illustration, \"screen\" for an image shown on a screen;\n"
    "- \"box_2d\": [ymin, xmin, ymax, xmax] normalized to 0-1000.\n"
    "If an object is a toy, picture or screen image of something, label and cdi_word name what it shows, and "
    "format says what kind of depiction it is. Include body parts, clothing, furniture and parts of the room. "
    "Label any person just \"person\", without describing them.\n"
    "Word list: {{words}}"
)

DETECT_OPEN_FORMAT_PROMPT = (
    "Return JSON with \"objects\": every clearly visible object in the frame (at most {max_obj}). For each:\n"
    "- \"label\": the most precise name for it that people use in everyday life, as a short lowercase name;\n"
    "- \"format\": \"real\" for a real object, \"toy\" for a toy version of something, \"photo\" for a "
    "photograph, \"drawing\" for a drawing, cartoon, painting or illustration, \"screen\" for an image shown on a screen;\n"
    "- \"box_2d\": [ymin, xmin, ymax, xmax] normalized to 0-1000.\n"
    "If an object is a toy, picture or screen image of something, label names what it shows, and "
    "format says what kind of depiction it is. Include body parts, clothing, furniture and parts of the room. "
    "Label any person just \"person\", without describing them.\n"
)

VERIFY_PROMPT = (
    "Return JSON with \"answers\": one entry per word below, with \"word\" and \"is_object\" "
    "(true if the main object in the crop is that kind of thing, else false). Judge each "
    "word independently; more than one or none can be true.\n"
    "Words: {words}"
)

def load_vocab():
    labels = [d["name"] for d in json.load(open(LABELS_JSON))]
    cdi = pd.read_csv(CDI_CSV)
    dom = {}
    for col in ("english_gloss", "uni_lemma", "item_definition"):
        for w, c in zip(cdi[col].astype(str).str.lower(), cdi["category"]):
            dom.setdefault(w, c)
    domains = {w: dom.get(w.lower(), "unknown") for w in labels}
    return labels, domains

def load_frames(path=None):
    """One unit per gold frame; the gold crops on it are scored against its boxes.
    path: another frame list (unit_id, video, frame_id, frame_path, category), e.g.
    out/depiction_frames.csv."""
    if path is not None:
        f = pd.read_csv(path, dtype={"frame_id": str})[["unit_id", "video", "frame_id", "frame_path", "category"]]
        f["crop_id"] = f.unit_id
        return f.sort_values("unit_id").reset_index(drop=True)
    g = pd.read_csv(OUT_DIR / "gold_frames.csv", dtype={"frame_id": str})
    f = g.groupby("frame_path", as_index=False).agg(video=("video", "first"), frame_id=("frame_id", "first"),
                                                     category=("category", "first"))
    f["unit_id"] = f.video + "/" + f.frame_id
    f["crop_id"] = f.unit_id  # so subsample() can sort
    return f.sort_values("unit_id").reset_index(drop=True)

def prompt_for(task, row, labels):
    if task == "name":
        return NAME_PROMPT.format(words=", ".join(labels))
    if task == "detect_open":
        return DETECT_OPEN_PROMPT.format(max_obj=MAX_OBJ)
    if task == "detect_combo":
        return DETECT_COMBO_PROMPT.format(max_obj=MAX_OBJ).format(words=", ".join(labels))
    if task == "detect_open_format":
        return DETECT_OPEN_FORMAT_PROMPT.format(max_obj=MAX_OBJ)
    if task == "detect_combo_nocap":
        return DETECT_COMBO_PROMPT.replace(" (at most {max_obj})", "").format(words=", ".join(labels))
    if task == "detect_open_neutral":
        return DETECT_OPEN_NEUTRAL_PROMPT.format(max_obj=MAX_OBJ)
    if task == "detect":
        return DETECT_PROMPT.format(words=", ".join(labels), max_obj=MAX_OBJ)
    words = [row.category, row.foil_same, row.foil_other]
    return VERIFY_PROMPT.format(words=", ".join(words[i] for i in row.word_order))
