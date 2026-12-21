#!/usr/bin/env python3
"""SI figure (2D maps, mds_all) and an unused mock-up (depiction_effect) for the depiction story; first written as mock-ups of two candidate panels for the depiction story (2026-11-24); aggregate data only (category means).

1  depiction effect per domain: BabyView with all formats -> real objects only (Delta/SD, +-1 SE, structure_150 stats),
   the other datasets as colored ticks for reference
2  2D maps of the category means (classical MDS of the RDM used everywhere: cosine distance between z-scored DINOv3
   category means), BabyView all formats, BabyView real only and THINGS; the latter two rotated onto the first
   (orthogonal Procrustes) so the maps are comparable; dots colored by THINGS-27 domain
Outputs: results/structure_150/mock_depiction_effect.{pdf,png}, mock_mds.{pdf,png}
  QOV_LABELS=renamed QOV_CATS=core QOV_DOMAINS=things27 python mock_depiction_panels.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.spatial import ConvexHull  # noqa: E402

import data_driven_clusters as DD  # noqa: E402
import fig_style as FS  # noqa: E402
import structure_150 as S150  # noqa: E402

OUT = S150.OUT
SI_OUT = DD.HERE.parent / "manuscript-2026" / "revision_private" / "manuscript_revision" / "figures_things27"
DC, DL, C = FS.DOMAIN_COLOR, FS.DOMAIN_LABEL, FS.DS_COLOR
INK, MUTED = "#222222", "#6B6B6B"
REAL = "#8DB3E2"
OTH = ["vedb", "lvis", "things", "imagenet"]
NAME = {"vedb": "VEDB", "lvis": "LVIS", "things": "THINGS", "imagenet": "ImageNet"}


def style():
    FS.apply()
    plt.rcParams.update({"font.size": 7.5, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.7})


def depiction_effect():
    S = pd.read_csv(OUT / "strength.csv"); S = S[S.grouping == "THINGS-27 domains"].set_index(["group", "dataset"])
    doms = ["animal", "vehicle", "food", "clothing", "furniture", "home decor", "container", "tool", "electronic device"]
    rows = ["ALL"] + doms
    fig, ax = plt.subplots(figsize=(3.6, 3.3)); fig.subplots_adjust(left=0.36, right=0.97, top=0.84, bottom=0.13)
    mk = {"vedb": "s", "lvis": "^", "things": "D", "imagenet": "v"}
    for i, r in enumerate(rows):
        y = i + (0.35 if i else 0)
        a, ra = S.loc[(r, "bv_all")], S.loc[(r, "bv_real")]
        for k in OTH:
            ax.plot(S.loc[(r, k)].delta_sd, y, mk[k], ms=3.6, mfc="white", mec=C[k], mew=0.9, zorder=2)
        ax.annotate("", xy=(ra.delta_sd, y), xytext=(a.delta_sd, y),
                    arrowprops=dict(arrowstyle="-|>", color="0.45", lw=1.0, shrinkA=4, shrinkB=4, mutation_scale=7), zorder=3)
        ax.errorbar(a.delta_sd, y, xerr=a.se, fmt="o", ms=5.5, color=C["bv"], lw=0.8, zorder=4)
        ax.errorbar(ra.delta_sd, y, xerr=ra.se, fmt="o", ms=5.5, color=REAL, mec=C["bv"], mew=0.6, lw=0.8, zorder=4)
    ax.axhline(0.68, color="0.85", lw=0.6)
    ax.set_yticks([i + (0.35 if i else 0) for i in range(len(rows))],
                  ["all domains"] + [f"{DL.get(d, d)} ({int(S.loc[(d, 'bv_all')].n)})" for d in doms])
    for t, r in zip(ax.get_yticklabels(), rows):
        t.set_color(INK if r == "ALL" else DC.get(r, MUTED)); t.set_fontweight("bold")
    ax.invert_yaxis(); ax.set_xlim(0, 3.7); ax.set_xlabel("domain clustering (Δ/SD)")
    ax.tick_params(axis="y", length=0)
    h = [plt.Line2D([], [], marker="o", ls="", ms=5.5, color=C["bv"]),
         plt.Line2D([], [], marker="o", ls="", ms=5.5, color=REAL, mec=C["bv"], mew=0.6)]
    h += [plt.Line2D([], [], marker=mk[k], ls="", ms=3.6, mfc="white", mec=C[k], mew=0.9) for k in OTH]
    fig.legend(h, ["BabyView, all formats", "BabyView, real only"] + [NAME[k] for k in OTH], loc="upper left",
               bbox_to_anchor=(0.02, 0.99), ncol=3, frameon=False, fontsize=6.8, handletextpad=0.2, columnspacing=0.9)
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"mock_depiction_effect.{ext}", dpi=300)
    plt.close(fig)


def cmds(D, k=2):
    n = len(D); J = np.eye(n) - 1 / n; B = -0.5 * J @ (D ** 2) @ J
    w, v = np.linalg.eigh(B); o = np.argsort(w)[::-1]; w, v = w[o], v[:, o]
    return v[:, :k] * np.sqrt(np.maximum(w[:k], 0)), w[:k].sum() / w[w > 0].sum()


def procrustes_onto(X, ref):
    Xc, Rc = X - X.mean(0), ref - ref.mean(0)
    U, _, Vt = np.linalg.svd(Xc.T @ Rc); Rm = U @ Vt
    s = np.linalg.norm(Rc) / np.linalg.norm(Xc)
    return Xc @ Rm * s


def mds():
    cats, D = S150.data()
    th = pd.read_csv(DD.HERE.parents[1] / "data" / "category_domains_things27.csv", index_col=0).domain_analysis.reindex(cats)
    g = np.array([d if isinstance(d, str) and d in DC and not d.startswith("other") else "other" for d in th])
    sets = [("bv_all", "BabyView, all formats"), ("bv_real", "BabyView, real objects only"), ("things", "THINGS")]
    Y, var = {}, {}
    for k, _ in sets:
        Y[k], var[k] = cmds(D[k])
    for k, _ in sets[1:]:
        Y[k] = procrustes_onto(Y[k], Y["bv_all"])
    Y["bv_all"] = Y["bv_all"] - Y["bv_all"].mean(0)
    lab = ["dog", "cat", "lion", "fish", "truck", "bus", "bicycle", "pizza", "shirt", "chair", "phone", "cup"]
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.75)); fig.subplots_adjust(left=0.01, right=0.99, top=0.80, bottom=0.03, wspace=0.06)
    lim = max(np.abs(np.vstack(list(Y.values()))).max() * 1.08, 0)
    for ax, (k, title) in zip(axs, sets):
        P = Y[k]
        for d in ("animal", "vehicle"):
            ix = np.flatnonzero(g == d)
            hp = P[ix][ConvexHull(P[ix]).vertices]
            ax.fill(hp[:, 0], hp[:, 1], color=DC[d], alpha=0.13, lw=0)
            ax.plot(np.r_[hp[:, 0], hp[0, 0]], np.r_[hp[:, 1], hp[0, 1]], color=DC[d], lw=0.8, alpha=0.8)
        o = g == "other"
        ax.scatter(P[o, 0], P[o, 1], s=7, color="#CFCFCF", lw=0, zorder=2)
        for d in dict.fromkeys(g[~o]):
            ix = g == d
            ax.scatter(P[ix, 0], P[ix, 1], s=11, color=DC[d], lw=0.3, ec="white", zorder=3)
        for c in lab:
            i = cats.index(c)
            ax.annotate(c, P[i], xytext=(3, 2), textcoords="offset points", fontsize=5.8, color=INK, zorder=4)
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(True); sp.set_color("0.85"); sp.set_linewidth(0.6)
        col = C["bv"] if k.startswith("bv") else C[k]
        ax.set_title(title, loc="left", fontsize=8, fontweight="bold", color=col, pad=2)
        ax.text(0.98, 0.02, f"2D: {var[k]:.0%} of variance", transform=ax.transAxes, ha="right", va="bottom",
                fontsize=5.8, color=MUTED)
    doms = [d for d in FS.DOMAIN_ORDER if d in set(g) and d != "other"]
    h = [plt.Line2D([], [], marker="o", ls="", ms=4, color=DC[d]) for d in doms] + \
        [plt.Line2D([], [], marker="o", ls="", ms=3.5, color="#CFCFCF")]
    fig.legend(h, [DL.get(d, d) for d in doms] + ["other"], loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=10,
               frameon=False, fontsize=6.5, handletextpad=0.1, columnspacing=0.8)
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"mock_mds.{ext}", dpi=300)
    plt.close(fig)


def smacof2(D, seed=0):
    """Metric MDS (SMACOF) in 2D, started from classical MDS; Kruskal stress-1 of the fit."""
    from sklearn.manifold import MDS
    X0, _ = cmds(D)
    METRIC = __import__("os").environ.get("MDS_METRIC", "0") == "1"
    m = MDS(n_components=2, dissimilarity="precomputed", metric=True, n_init=1, max_iter=1000, eps=1e-6,
            random_state=seed, normalized_stress=False)
    X = m.fit_transform(D, init=X0)
    if not METRIC:                                         # non-metric: fit the rank order of distances only
        m = MDS(n_components=2, dissimilarity="precomputed", metric=False, n_init=1, max_iter=1000, eps=1e-7,
                random_state=seed, normalized_stress=True)
        X = m.fit_transform(D, init=X)
    from scipy.spatial.distance import pdist, squareform
    d = pdist(X); t = squareform(D, checks=False)
    if METRIC:
        b = (d @ t) / (d @ d); stress = np.sqrt(((t - b * d) ** 2).sum() / (t ** 2).sum())
    else:
        from sklearn.isotonic import IsotonicRegression
        dh = IsotonicRegression().fit_transform(t, d); stress = np.sqrt(((d - dh) ** 2).sum() / (d ** 2).sum())
    return X, stress


def mds_all():
    """One 2D map per dataset (metric MDS of each RDM), all rotated and scaled onto BabyView with all formats
    (orthogonal Procrustes) so positions are comparable; hulls around animals, vehicles and food."""
    cats, D = S150.data()
    th = pd.read_csv(DD.HERE.parents[1] / "data" / "category_domains_things27.csv", index_col=0).domain_analysis.reindex(cats)
    g = np.array([d if isinstance(d, str) and d in DC and not d.startswith("other") else "other" for d in th])
    sets = [("bv_all", "BabyView, all formats", C["bv"]), ("bv_real", "BabyView, real objects only", C["bv"]),
            ("vedb", "VEDB", C["vedb"]), ("lvis", "LVIS", C["lvis"]), ("things", "THINGS", C["things"]),
            ("imagenet", "ImageNet", C["imagenet"])]
    SS = pd.read_csv(OUT / "strength.csv"); SS = SS[SS.grouping == "THINGS-27 domains"].set_index(["group", "dataset"])
    Y, st = {}, {}
    for k, *_ in sets:
        Y[k], st[k] = smacof2(D[k])
    ref = Y["bv_all"] - Y["bv_all"].mean(0); Y["bv_all"] = ref
    for k, *_ in sets[1:]:
        Y[k] = procrustes_onto(Y[k], ref)
    pd.DataFrame({f"{k}_{a}": Y[k][:, j] for k, *_ in sets for j, a in enumerate("xy")}, index=cats).assign(domain=g) \
        .to_csv(OUT / "mock_mds_all_coords.csv")
    lab = {"dog": (3, 2), "lion": (3, 2), "truck": (3, -6), "bus": (3, 2), "pizza": (3, 2), "cup": (3, 2)}
    HULL = ("animal", "vehicle", "food")
    fig, axs = plt.subplots(2, 3, figsize=(7.0, 5.0)); fig.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.01,
                                                                              wspace=0.05, hspace=0.12)
    lim = np.abs(np.vstack(list(Y.values()))).max() * 1.06
    for ax, (k, title, col) in zip(axs.flat, sets):
        P = Y[k]
        for d in HULL:                                     # outline around the domain's central 80% (nearest its median)
            ix = np.flatnonzero(g == d)
            r = np.linalg.norm(P[ix] - np.median(P[ix], 0), axis=1); ix = ix[np.argsort(r)[:max(3, int(np.ceil(0.8 * len(ix))))]]
            hp = P[ix][ConvexHull(P[ix]).vertices]
            ax.fill(hp[:, 0], hp[:, 1], color=DC[d], alpha=0.14, lw=0, zorder=1)
            ax.plot(np.r_[hp[:, 0], hp[0, 0]], np.r_[hp[:, 1], hp[0, 1]], color=DC[d], lw=0.9, zorder=1)
        o = g == "other"
        ax.scatter(P[o, 0], P[o, 1], s=6, color="#D4D4D4", lw=0, zorder=2)
        for d in dict.fromkeys(g[~o]):
            ix = g == d
            ax.scatter(P[ix, 0], P[ix, 1], s=10 if d in HULL else 7, color=DC[d], lw=0.3, ec="white", zorder=3,
                       alpha=1 if d in HULL else 0.75)
        for c, off in lab.items():
            ax.annotate(c, P[cats.index(c)], xytext=off, textcoords="offset points", fontsize=5.8, color=INK, zorder=4)
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(True); sp.set_color("0.85"); sp.set_linewidth(0.6)
        ax.set_title(title, loc="left", fontsize=8.5, fontweight="bold", color=col, pad=2)
        ax.text(0.98, 0.02, f"stress = {st[k]:.2f}", transform=ax.transAxes, ha="right", va="bottom", fontsize=5.8, color=MUTED)
        ax.text(0.02, 0.025 + 0.055 * len(HULL), "clustering (Δ/SD)", transform=ax.transAxes, ha="left", va="bottom",
                fontsize=5.8, color=MUTED)
        for j, d in enumerate(HULL):                       # the measured clustering next to the picture
            ax.text(0.02, 0.025 + 0.055 * (len(HULL) - 1 - j), f"{DL.get(d, d)} {SS.loc[(d, k)].delta_sd:.2f}",
                    transform=ax.transAxes, ha="left", va="bottom", fontsize=6, color=DC[d], fontweight="bold")
    doms = [d for d in FS.DOMAIN_ORDER if d in set(g) and d != "other"]
    h = [plt.Line2D([], [], marker="o", ls="", ms=4, color=DC[d]) for d in doms] + \
        [plt.Line2D([], [], marker="o", ls="", ms=3.5, color="#D4D4D4")]
    fig.legend(h, [DL.get(d, d) for d in doms] + ["other"], loc="upper center", bbox_to_anchor=(0.5, 0.995), ncol=10,
               frameon=False, fontsize=6.5, handletextpad=0.1, columnspacing=0.8)
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"mock_mds_all.{ext}", dpi=300)
        fig.savefig(SI_OUT / f"figS_mds_maps.{ext}", dpi=300)
    plt.close(fig)
    print({k: round(v, 3) for k, v in st.items()})


if __name__ == "__main__":
    style(); mds_all()
