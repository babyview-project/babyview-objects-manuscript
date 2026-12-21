#!/usr/bin/env python3
"""Mock (2026-11-30): what structure is available from depictions alone? BabyView all formats / real only / depicted
only RDMs on the categories with >= 30 depicted AND >= 10 real BabyView exemplars (same order as Fig. 4), their
agreement (Spearman rho) with VEDB, LVIS, THINGS and ImageNet, and each domain's clustering (Delta/SD, +-1 SE from
2,000 within-domain category bootstraps).
Outputs: results/structure_150/mock_depicted_only.{pdf,png}, mock_depicted_only_{agreement,clustering}.csv
  QOV_LABELS=renamed QOV_CATS=core QOV_DOMAINS=things27 python mock_depicted_rdm.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from scipy.stats import spearmanr

import make_main_figures as F
import data_driven_clusters as DD
import domainwise_versions as DV

Q, FS, M, C, DC, DL, INK, MUTED = F.Q, F.FS, F.M, F.C, F.DC, F.DL, F.INK, F.MUTED
OUT = M.HERE / "results" / "structure_150"
MIN_N, MIN_R, N_BOOT = 30, 10, 2000
VS = ["bv_all", "bv_real", "bv_depicted"]
OTH = ["vedb", "lvis", "things", "imagenet"]
KS = VS + OTH
COL = {"bv_all": C["bv"], "bv_real": "#8DB3E2", "bv_depicted": "#7B4FA0", **{k: C[k] for k in OTH}}
NM = {"bv_all": "BabyView, all formats", "bv_real": "BabyView, real only", "bv_depicted": "BabyView, depicted only",
      **{k: F.DSN[k] for k in OTH}}
SH = {"bv_all": "BV all", "bv_real": "BV real", "bv_depicted": "BV depicted", **{k: F.DSN[k] for k in OTH}}


def main():
    F.style()
    Sa, Sr, na, nr, _ = DV.pooled("open_renamed", DD.CATS)
    keep = {c for c, a, r in zip(DD.CATS, na, nr) if a - r >= MIN_N and r >= MIN_R}
    V = DV.versions(Sa, Sr, na, nr)
    T = Q.tables()
    z = np.load(M.HERE / f"out/crossdataset_renamed{F._T}/tables_dinov3.npz", allow_pickle=True)
    T["lvis"] = pd.DataFrame(z["lvis__means"], index=list(z["lvis__categories"]))
    for k in VS:
        T[k] = pd.DataFrame(V[k], index=DD.CATS)
    order = [c for c in Q._rdm_order(T) if c in keep]; n = len(order); iu = np.triu_indices(n, 1)
    R = {k: Q.rdm(T[k], order) for k in KS}
    doms = np.array([Q.DDOM.get(c, "other") for c in order])
    starts = [0] + [i for i in range(1, n) if doms[i] != doms[i - 1]]; ends = starts[1:] + [n]
    uds = [doms[a] for a in starts]
    groups = [d for d in uds if d != "other" and (doms == d).sum() >= 3]

    # agreement
    A = pd.DataFrame([[spearmanr(R[a][iu], R[b][iu]).statistic for b in KS] for a in KS], index=KS, columns=KS)
    A.to_csv(OUT / "mock_depicted_only_agreement.csv")
    # clustering per domain, bootstrap SE (same draws for every dataset)
    rng = np.random.default_rng(0)
    est = {k: DV.gdelta(R[k], doms, groups) for k in KS}
    boots = {k: [] for k in KS}
    gi = {d: np.flatnonzero(doms == d) for d in set(doms)}
    for _ in range(N_BOOT):
        ix = np.sort(np.concatenate([rng.choice(v, len(v), replace=True) for v in gi.values()]))
        for k in KS:
            boots[k].append(DV.gdelta(R[k], doms, groups, ix))
    Sx = pd.DataFrame([{"dataset": k, "group": g, "delta_sd": est[k][j], "se": np.nanstd(np.array(boots[k])[:, j]),
                        "n": int((doms == g).sum())} for k in KS for j, g in enumerate(groups)])
    Sx.to_csv(OUT / "mock_depicted_only_clustering.csv", index=False)

    # figure
    W, H = 7.0, 5.25
    fig = plt.figure(figsize=(W, H)); fx = lambda x: x / W; fy = lambda y: 1 - y / H  # noqa: E731
    LAB, ST, sz, g_ = 0.74, 0.07, 1.62, 0.16
    strip = ListedColormap([DC.get(d, "#BBBBBB") for d in uds]); sid = np.repeat(np.arange(len(uds)), np.diff(starts + [n]))
    for i, k in enumerate(VS):
        x0, y0 = LAB + i * (sz + g_), 0.48
        ax = fig.add_axes([fx(x0), fy(y0 + sz), fx(sz), sz / H])
        ax.imshow(Q._pct(R[k]), cmap="viridis", vmin=0, vmax=1, interpolation="nearest")
        for a in starts[1:]:
            ax.axhline(a - .5, color="white", lw=0.35); ax.axvline(a - .5, color="white", lw=0.35)
        for a, b, d in zip(starts, ends, uds):
            if d != "other":
                ax.add_patch(plt.Rectangle((a - .5, a - .5), b - a, b - a, fill=False, ec=DC.get(d, MUTED), lw=1.5))
        ax.axis("off")
        for (rect, img) in (([x0 - ST - 0.02, y0, ST, sz], sid[:, None]), ([x0, y0 - 0.02 - ST, sz, ST], sid[None, :])):
            s_ = fig.add_axes([fx(rect[0]), fy(rect[1] + rect[3]), fx(rect[2]), rect[3] / H])
            s_.imshow(img, cmap=strip, aspect="auto", vmin=-.5, vmax=len(uds) - .5, interpolation="nearest"); s_.axis("off")
        if i == 0:
            for a, b, d in zip(starts, ends, uds):
                fig.text(fx(x0 - ST - 0.07), fy(y0 + sz * ((a + b) / 2) / n),
                         DL.get(d, d).replace("electronic device", "electronics"), ha="right", va="center", fontsize=6.3,
                         color=DC.get(d, MUTED), fontweight="bold")
        sub = (f"{n} categories" if k == "bv_all" else
               f"ρ with all formats = {A.loc[k, 'bv_all']:.2f}".replace("0.", "."))
        fig.text(fx(x0), fy(y0 - 0.25), NM[k], fontsize=8.5, fontweight="bold", color=COL[k], va="bottom")
        fig.text(fx(x0), fy(y0 - 0.12), sub, fontsize=6.8, color=MUTED, va="bottom")
    fig.text(fx(0.02), fy(0.06), "A", fontsize=12, fontweight="bold", va="top")

    # B: agreement with the other datasets (rows: BabyView versions; columns: other datasets)
    yb = 0.48 + sz + 0.30
    fig.text(fx(0.02), fy(yb - 0.05), "B", fontsize=12, fontweight="bold", va="top")
    cell = 0.36
    ah = fig.add_axes([fx(LAB + 0.05), fy(yb + 0.42 + 3 * cell), fx(4 * cell), 3 * cell / H])
    gm = ListedColormap(plt.get_cmap("Greys")(np.linspace(0.12, 0.85, 256)))
    Ab = A.loc[VS, OTH].values
    ah.imshow(Ab, cmap=gm, vmin=0, vmax=1, interpolation="nearest")
    for i in range(3):
        for j in range(4):
            ah.text(j, i, f"{Ab[i, j]:.2f}".lstrip("0"), ha="center", va="center", fontsize=7,
                    color="white" if Ab[i, j] > .55 else INK)
    for a in range(1, 4):
        ah.axvline(a - .5, color="white", lw=0.8)
    for a in range(1, 3):
        ah.axhline(a - .5, color="white", lw=0.8)
    ah.set_yticks(range(3), [SH[k] for k in VS], fontsize=6.8); ah.set_xticks(range(4), [SH[k] for k in OTH], fontsize=6.8, rotation=40,
                                                                   ha="right", rotation_mode="anchor")
    ah.tick_params(length=0, pad=2); [sp.set_visible(False) for sp in ah.spines.values()]
    for t_, k_ in list(zip(ah.get_yticklabels(), VS)) + list(zip(ah.get_xticklabels(), OTH)):
        t_.set_color(COL[k_]); t_.set_fontweight("bold")
    fig.text(fx(0.30), fy(yb + 0.30), "RDM agreement (Spearman ρ)", fontsize=7.5, color=MUTED, va="bottom")

    # C: clustering per domain, all seven datasets
    xc0 = LAB + 0.05 + 4 * cell + 0.75
    fig.text(fx(xc0 - 0.45), fy(yb - 0.05), "C", fontsize=12, fontweight="bold", va="top")
    ax = fig.add_axes([fx(xc0), fy(yb + 0.62 + 1.75), fx(W - 0.1 - xc0), 1.75 / H])
    nb = len(KS); bw = 0.8 / nb
    for j, k in enumerate(KS):
        e = Sx[Sx.dataset == k].set_index("group").loc[groups]
        ax.bar(np.arange(len(groups)) - 0.4 + bw * (j + .5), e.delta_sd, yerr=e.se, width=bw * 0.92, color=COL[k],
               error_kw=dict(lw=0.5, capsize=0, ecolor=INK), label=NM[k])
    ax.set_xticks(range(len(groups)), [f"{DL.get(g, g).replace('electronic device', 'electronics').replace('home decor', 'decor')}\n({int((doms == g).sum())})"
                                       for g in groups], fontsize=6.3)
    for t_, g in zip(ax.get_xticklabels(), groups):
        t_.set_color(DC.get(g, MUTED)); t_.set_fontweight("bold")
    ax.set_ylabel("clustering (Δ/SD)", fontsize=7); ax.tick_params(axis="y", labelsize=6.5)
    ax.grid(axis="y", color="0.9", lw=0.5); ax.set_axisbelow(True); ax.set_xlim(-0.5, len(groups) - 0.5)
    ax.legend(ncol=4, fontsize=6.3, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.02), handlelength=1,
              columnspacing=0.9, borderaxespad=0)
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"mock_depicted_only.{ext}", dpi=300)
    print(n, "categories"); print(A.round(2).to_string())
    print(Sx.pivot(index="group", columns="dataset", values="delta_sd")[KS].round(2).to_string())


if __name__ == "__main__":
    main()
