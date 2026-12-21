#!/usr/bin/env python3
"""Category-level data for the public explorer (no images, no frame or video ids, no ages, no subject ids).

  site/data/categories.json  per main-set category: domain, frame prevalence (BabyView, VEDB; all formats and real
                              objects), format shares (BabyView, VEDB, THINGS), cosine similarity of BabyView's category
                              mean to each dataset's, crowd precision
  site/data/rdms.json         150 x 150 RDMs (z-scored DINOv3 category means, cosine distance; Fig. 5) for BabyView
                              (all formats), VEDB, LVIS, THINGS and ImageNet, in Fig. 5's order; Delta/SD per dataset;
                              Spearman agreement with BabyView
  site/data/children.json     the 18 densely recorded children of the main text (Results, "Idiosyncratic experiences"),
                              relabeled Child 1..18 in random order: categories, RDM agreement with the other children's
                              pooled RDM and with THINGS, Delta/SD vs THINGS on the same categories, and each child's RDM
                              (categories the child saw fewer than 5 times left blank)

  QOV_LABELS=renamed QOV_CATS=core QOV_DOMAINS=things27 python build_public_tables.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
QOV = HERE.parent
sys.path.insert(0, str(QOV)); sys.path.insert(0, str(QOV))
for k, v in dict(QOV_LABELS="renamed", QOV_CATS="core", QOV_DOMAINS="things27").items():
    assert os.environ.get(k) == v, f"set {k}={v}"
import qwen_panels as Q  # noqa: E402
from make_manuscript_figures import domain_stats  # noqa: E402

RES = QOV / "results"
SITE = HERE / "site" / "data"
KEYS = ["bv", "vedb", "lvis", "things", "imagenet"]
NAMES = {"bv": "BabyView (children)", "vedb": "VEDB (adults)", "lvis": "LVIS", "things": "THINGS", "imagenet": "ImageNet"}
r3 = lambda x: None if x is None or not np.isfinite(x) else round(float(x), 4)


def categories(order):
    pv = pd.read_csv(RES / "main_set_things27" / "prevalence.csv").set_index("category")
    fm = pd.read_csv(RES / "main_set_things27" / "format_by_category_main.csv").set_index("category")
    sm = pd.read_csv(RES / "main_set_things27" / "similarity_categorywise.csv").pivot(index="category", columns="other",
                                                                                    values="cosine")
    cp = pd.read_csv(RES / "figure_data_things27" / "figS_crowd_precision.csv")
    cp = cp.set_index("category").precision if "precision" in cp else pd.Series(dtype=float)
    out = []
    for c in order:
        f = fm.loc[c]
        out.append(dict(
            name=c, domain=Q.DDOM[c],
            prevalence={k: r3(pv.loc[c, k]) for k in ("bv_all", "bv_real", "vedb_all", "vedb_real")},
            format={d: {k: r3(f[f"{d}_{k}"]) for k in ("real", "toy", "picture", "screen")} | {"n": int(f[f"{d}_n"])}
                    for d in ("bv", "vedb", "things")},
            similarity={k: r3(sm.loc[c, k]) if k in sm.columns and c in sm.index else None
                        for k in ("vedb", "lvis", "things", "imagenet")},
            crowd_precision=r3(cp.get(c, np.nan))))
    return out


def main():
    SITE.mkdir(parents=True, exist_ok=True)
    T = Q.tables()
    z = np.load(QOV / f"out/crossdataset_renamed{Q._T}/tables_dinov3.npz", allow_pickle=True)
    T["lvis"] = pd.DataFrame(z["lvis__means"], index=list(z["lvis__categories"]))
    order = Q._rdm_order(T); n = len(order); iu = np.triu_indices(n, 1)
    assert n == 150, n
    R = {k: Q.rdm(T[k], order) for k in KEYS}
    rdms = dict(categories=order, domains=[Q.DDOM[c] for c in order], names=NAMES,
                matrices={k: [[r3(x) for x in row] for row in R[k]] for k in KEYS},
                delta_sd={k: r3(domain_stats(R[k], order)) for k in KEYS},
                rho_with_bv={k: r3(spearmanr(R[k][iu], R["bv"][iu]).statistic) for k in KEYS if k != "bv"})
    json.dump(rdms, open(SITE / "rdms.json", "w"), separators=(",", ":"))
    print("delta/sd", rdms["delta_sd"], "rho", rdms["rho_with_bv"])

    json.dump(categories(order), open(SITE / "categories.json", "w"), separators=(",", ":"))

    # ---- the 18 children (main text), anonymized
    st = pd.read_csv(RES / f"open_renamed{Q._T}" / "top_children_rdm_stats.csv")
    seen = pd.read_csv(RES / f"open_renamed{Q._T}" / "top_children_categories.csv").set_index("category")
    zz = np.load(QOV / "out" / "private" / f"open_renamed{Q._T}" / "sums_dinov3.npz", allow_pickle=True)
    subj, cats = list(zz["subjects"]), list(zz["categories"]); S, N = zz["sum_all"], zz["n_all"]
    rng = np.random.default_rng(20261220)
    perm = rng.permutation(len(st))                             # random relabeling: no link to subject ids or order
    kids = []
    for new, i in enumerate(perm, 1):
        r = st.iloc[i]; s = subj.index(r.subject)
        have = [c for c in order if bool(seen.loc[c, r.subject])]
        ci = [cats.index(c) for c in have]
        CM = pd.DataFrame(S[s][ci] / N[s][ci, None], index=have)
        D = Q.rdm(CM, have); pos = {c: k for k, c in enumerate(have)}
        M = [[(r3(D[pos[a], pos[b]]) if a in pos and b in pos else None) for b in order] for a in order]
        kids.append(dict(label=f"Child {new}", categories=int(r.categories), rho_others=r3(r.rho_others_bv),
                         rho_things=r3(r.rho_things), delta_sd=r3(r.child_dsd), things_delta_sd=r3(r.things_dsd),
                         q=r3(r.q_bh), rdm=M))
    kids.sort(key=lambda k: int(k["label"].split()[1]))
    json.dump(dict(children=kids, order=order), open(SITE / "children.json", "w"), separators=(",", ":"))
    m = np.mean([k["rho_others"] for k in kids])
    print(f"children {len(kids)}; mean rho with others' pooled RDM {m:.3f}; mean delta/sd "
          f"{np.mean([k['delta_sd'] for k in kids]):.3f}")
    for f in SITE.glob("*.json"):
        print(f.name, f"{f.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
