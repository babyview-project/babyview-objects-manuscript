"""Where the data and results are, and loaders for every input the notebooks read (see data/README.md).

Paths: data/ and results/ next to code/ (Code Ocean: /data and /results). Override with BVO_DATA / BVO_RESULTS.
"""
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(os.environ.get("BVO_DATA", ROOT / "data"))
RESULTS = Path(os.environ.get("BVO_RESULTS", ROOT / "results"))
FIGURES = RESULTS / "figures"
TABLES = RESULTS / "tables"
PRE = DATA / "precomputed"


def out(part, name):
    """results/tables/<part>/<name>, folder created."""
    p = TABLES / part
    p.mkdir(parents=True, exist_ok=True)
    return p / name


def read_list(path):
    return [line.strip() for line in open(path) if line.strip()]


# ---- categories -----------------------------------------------------------------------------------------------------
MAIN = read_list(DATA / "categories" / "main_set_150.txt")            # the 150 categories of every main result
REAL = read_list(DATA / "categories" / "main_set_real_136.txt")       # main-set categories every dataset has as real objects

# The 828 open-vocabulary categories: counts, the THINGS-27 domain, Qwen's hierarchy domain, and the exclusions
# (body parts and people: 795 categories remain).
CATEGORIES = pd.read_csv(DATA / "categories" / "open_vocabulary_categories.csv", index_col=0)
OPEN_795 = list(CATEGORIES.index[CATEGORIES.excluded.isna()])


def included(cats):
    """Boolean mask over cats: True = in the 795 open-vocabulary categories (not a body part, not a person)."""
    keep = set(OPEN_795)
    return np.array([str(c) in keep for c in cats])

# THINGS-27 domain. Categories whose THINGS-27 group has too few main-set categories are their own one-member domain
# ("other:<category>"): DOMAIN keeps them apart (bootstrap strata, Delta/SD), DISPLAY_DOMAIN pools them as "other".
DOMAIN = CATEGORIES.domain.to_dict()
DISPLAY_DOMAIN = {c: ("other" if str(d).startswith("other") else d) for c, d in DOMAIN.items()}
QWEN_DOMAIN = CATEGORIES.qwen_domain.to_dict()                        # Qwen's hierarchy (used to split "other" for display)
# Domain assignment after the coders' review (data/categories/category_domains_things27.csv); the clustering
# statistics on the main set use this column (categories outside the nine domains are "none")
DOMAINS_TABLE = pd.read_csv(DATA / "categories" / "category_domains_things27.csv", index_col=0)
ANALYSIS_DOMAIN = DOMAINS_TABLE.domain_analysis


def domain(c):
    return DISPLAY_DOMAIN.get(c, "other")


# ---- counts ---------------------------------------------------------------------------------------------------------
def frames_by_unit(ds):
    """Frames with each category, per child (BabyView) or session (VEDB): columns subject, cat, frames_all, frames_real."""
    return pd.read_csv(DATA / "counts" / ("bv_frames_by_child.csv" if ds == "bv" else "vedb_frames_by_session.csv"))


def frames_total(ds):
    """Sampled frames per child or session: columns subject, frames."""
    return pd.read_csv(DATA / "counts" / f"{ds}_frames_total.csv")


def prevalence(ds, formats="all", cats=None):
    """Share of all sampled frames with the category (pooled over children or sessions)."""
    f = frames_by_unit(ds)
    p = f.groupby("cat")[f"frames_{formats}"].sum() / frames_total(ds).frames.sum()
    return p if cats is None else p.reindex(cats).fillna(0)


def format_by_category():
    """Share of each category's detections that are real objects, toys, pictures, screens, per dataset."""
    return pd.read_csv(DATA / "counts" / "format_by_category.csv")


# ---- embeddings -----------------------------------------------------------------------------------------------------
def dataset_means():
    """DINOv3 category means per dataset: bv, bv_real, vedb, vedb_real, things, imagenet, lvis (DataFrames, category x 768)."""
    z = np.load(DATA / "embeddings" / "dataset_means.npz", allow_pickle=True)
    return {k: pd.DataFrame(z[f"{k}__means"], index=list(z[f"{k}__categories"]))
            for k in ("bv", "bv_real", "vedb", "vedb_real", "things", "imagenet", "lvis")}


def bv_sums():
    """BabyView, per child: sums of the unit-normalized DINOv3 embeddings of every detection, all formats and real
    objects only, and the counts (subjects participant_01..35 x 828 categories x 768)."""
    return dict(np.load(DATA / "embeddings" / "bv_sums_by_child.npz", allow_pickle=True))


def vedb_sums():
    """VEDB (adults), pooled over sessions: the same sums."""
    return dict(np.load(DATA / "embeddings" / "vedb_sums.npz", allow_pickle=True))


def pooled(sums, cats):
    """Sums and counts pooled over children for `cats`: Sa, Sr (all, real), na, nr."""
    ci = [list(sums["categories"]).index(c) for c in cats]
    Sa = sums["sum_all"][:, ci, :].astype(float).sum(0); Sr = sums["sum_real"][:, ci, :].astype(float).sum(0)
    na = sums["n_all"][:, ci].astype(float).sum(0); nr = sums["n_real"][:, ci].astype(float).sum(0)
    return Sa, Sr, na, nr


def versions(Sa, Sr, na, nr):
    """Category means of the three BabyView versions: all formats, real objects only, depicted only (toys, pictures, screens)."""
    return {"bv_all": Sa / np.maximum(na, 1)[:, None], "bv_real": Sr / np.maximum(nr, 1)[:, None],
            "bv_depicted": (Sa - Sr) / np.maximum(na - nr, 1)[:, None]}


def bv_month_sums():
    """BabyView per child x age month ("participant_07|14"), the 150 main-set categories, all formats."""
    return dict(np.load(DATA / "embeddings" / "bv_sums_by_child_month.npz", allow_pickle=True))


def bv_month_frames():
    """Frames sampled per child and month of age, and their mean age in months."""
    return pd.read_csv(DATA / "counts" / "bv_frames_by_child_month.csv")
