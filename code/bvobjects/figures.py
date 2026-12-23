"""The data figures, one function per figure in the paper. Each takes the tables its notebook computed and writes
results/figures/<name>.pdf and .png. Layout only: no statistics are computed here.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.cm import ScalarMappable
from matplotlib.colors import ListedColormap, Normalize

from . import style as S
from .data import FIGURES, domain
from .stats import percentile

DC, DL, C = S.DOMAIN_COLOR, S.DOMAIN_LABEL, S.DS_COLOR
INK, MUTED = S.INK, S.MUTED2


def save(fig, name, dpi=300, tight=False):
    FIGURES.mkdir(parents=True, exist_ok=True)
    kw = dict(bbox_inches="tight", pad_inches=0.08) if tight else {}
    for ext in ("pdf", "png"):
        fig.savefig(FIGURES / f"{name}.{ext}", dpi=dpi, **kw)
    plt.close(fig)
    return FIGURES / f"{name}.png"


def _domains_present(d):
    return [x for x in S.DOMAIN_ORDER if x in set(d)] + (["other"] if "other" in set(d) and "other" not in S.DOMAIN_ORDER else [])


# ---- Fig. 2 and Supplemental Fig. A3: the long tail ---------------------------------------------------------------
DOMAIN_GAP = 0.055     # gap between domain panels (figure fraction): room for the next panel's y tick labels


def _domain_legend(ax, doms):
    hs = [plt.Rectangle((0, 0), 1, 1, color=DC[x]) for x in doms]
    ax.legend(hs, [DL.get(x, x) for x in doms], loc="upper right", ncol=min(5, len(doms)), frameon=False, fontsize=6.5,
              handlelength=1.0, handletextpad=0.35, columnspacing=0.9, borderaxespad=0.2)


def _domain_panels(fig, p, d, doms, L, ncol, y, XL, XR):
    """One panel per domain: its 10 most frequent categories, n and the power-law alpha."""
    gap = DOMAIN_GAP; pw = (XR - XL - (ncol - 1) * gap) / ncol
    for k, x in enumerate(doms):
        r_, c_ = divmod(k, ncol)
        a = fig.add_axes([XL + c_ * (pw + gap), y(2.25 + 1.62 * r_ + 1.05), pw, 0.78 / fig.get_size_inches()[1]])
        qd = p[[dd == x for dd in d]]; n = len(qd); qd = qd.head(10)
        a.bar(np.arange(len(qd)), qd.values, width=0.8, color=DC[x], lw=0)
        a.set_xticks(np.arange(len(qd)), qd.index, rotation=60, ha="right", rotation_mode="anchor", fontsize=6.5)
        a.tick_params(axis="x", length=0, pad=1.5); a.set_xlim(-0.6, 9.6)
        al = f"\nα = {L.alpha[x]:.2f}" if x in L.index else ""
        a.set_title(DL.get(x, x), loc="left", fontsize=7.5, fontweight="bold", color=DC.get(x, INK), pad=2)
        a.text(0.98, 0.97, f"n = {n}{al}", transform=a.transAxes, ha="right", va="top", fontsize=6.5, color=MUTED)
        a.yaxis.set_major_locator(plt.MaxNLocator(3)); a.tick_params(axis="y", labelsize=6.5)
        a.spines[["top", "right"]].set_visible(False)


def long_tail(prev, fits, ds="bv", top=50, name="Fig2"):
    """Fig. 2 (BabyView) or Supplemental Fig. A3 (VEDB): the `top` most frequent main-set categories, named and colored
    by domain; below, one panel per domain with its 10 most frequent categories, n and alpha."""
    S.print_size()
    p = prev[f"{ds}_all"].sort_values(ascending=False) * 100
    d = [domain(c) for c in p.index]
    L = fits[(fits.dataset == ds) & (fits.formats == "all")].set_index("domain")
    doms = _domains_present(d)
    ncol = 4 if len(doms) <= 8 else 5; nrow = -(-len(doms) // ncol)
    H = 2.25 + 1.62 * nrow
    fig = plt.figure(figsize=(7.0, H)); y = lambda inch: 1 - inch / H  # noqa: E731  (inches from the top)
    XL, XR = 0.075, 0.99
    ax = fig.add_axes([XL, y(1.62), XR - XL, 1.38 / H])
    q = p.head(top)
    ax.bar(np.arange(len(q)), q.values, width=0.78, color=[DC[x] for x in d[:top]], lw=0)
    ax.set_xticks(np.arange(len(q)), q.index, rotation=60, ha="right", rotation_mode="anchor", fontsize=6.5)
    ax.tick_params(axis="x", length=0, pad=1.5); ax.set_xlim(-0.7, len(q) - 0.3)
    ax.yaxis.set_major_locator(plt.MaxNLocator(4)); ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.008, y(H / 2), "% of frames with a detection", rotation=90, ha="left", va="center", fontsize=8.5)
    ax.set_title(f"Children see a few categories very often (top {top} of {len(p)} categories; below: by domain)" if ds == "bv"
                 else f"{S.DS_NAME[ds]} (adults): top {top} of {len(p)} categories; below: by domain", loc="left")
    _domain_legend(ax, doms)
    _domain_panels(fig, p, d, doms, L, ncol, y, XL, XR)
    return save(fig, name)


# ---- Supplemental Fig. A4: BabyView vs VEDB prevalence ----------------------------------------------------------
def bv_vs_vedb(prev, rho, name="FigA4"):
    """Log-log scatter, points colored by domain; labels placed so they cover no other label or point."""
    import matplotlib.patheffects as pe
    from matplotlib.ticker import FuncFormatter
    from matplotlib.transforms import Bbox
    S.print_size()
    s = prev[(prev.bv_all > 0) & (prev.vedb_all > 0)]
    fig = plt.figure(figsize=(7.0, 6.6)); ax = fig.add_axes([0.10, 0.08, 0.86, 0.80])
    X, Y = s.vedb_all * 100, s.bv_all * 100
    ax.scatter(X, Y, s=34, c=[DC[domain(c)] for c in s.index], lw=0.5, edgecolors="white", zorder=3)
    lim = [min(X.min(), Y.min()) * 0.6, max(X.max(), Y.max()) * 1.6]
    ax.plot(lim, lim, color="0.6", lw=0.8, ls="--", zorder=0)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lim); ax.set_ylim(lim)
    fmt = FuncFormatter(lambda v, _: f"{v:g}"); ax.xaxis.set_major_formatter(fmt); ax.yaxis.set_major_formatter(fmt)
    ax.set_xlabel("% of frames with a detection, adults (VEDB)"); ax.set_ylabel("% of frames with a detection, children (BabyView)")
    fig.text(0.10, 0.985, f"Children vs adults (Spearman ρ = {rho:.2f})", fontsize=9, fontweight="bold", va="top")
    ax.text(0.03, 0.97, "seen more often by children", transform=ax.transAxes, va="top", fontsize=8.5, color=C["bv"])
    ax.text(0.97, 0.03, "seen more often by adults", transform=ax.transAxes, ha="right", va="bottom", fontsize=8.5, color=C["vedb"])
    r = np.log2(s.bv_all / s.vedb_all)
    lab = list(dict.fromkeys(list(r.nlargest(8).index) + list(r.nsmallest(8).index) + list(s.bv_all.nlargest(5).index)))
    fig.canvas.draw(); rend = fig.canvas.get_renderer()
    pts = ax.transData.transform(np.c_[X.values, Y.values]); rad = np.sqrt(34) / 2 * fig.dpi / 72 + 1.5
    blocked = [Bbox([[x - rad, y - rad], [x + rad, y + rad]]) for x, y in pts] + [t_.get_window_extent(rend) for t_ in ax.texts]
    ang = np.deg2rad([0, 180, 45, 135, 315, 225, 90, 270, 20, 160, 340, 200, 65, 115, 295, 245])
    names = list(s.index)
    for c in sorted(lab, key=lambda c: -abs(r[c])):
        x0, y0 = X[c], Y[c]; done = False
        for dist in (4, 7, 11, 16, 22, 30):
            for a_ in ang:
                dx, dy = dist * np.cos(a_), dist * np.sin(a_)
                ha = "left" if dx > 1 else "right" if dx < -1 else "center"; va = "bottom" if dy > 1 else "top" if dy < -1 else "center"
                kw = dict(xytext=(dx, dy), textcoords="offset points", fontsize=7.8, color=INK, ha=ha, va=va, zorder=5,
                          path_effects=[pe.withStroke(linewidth=2.2, foreground="white")])
                t = ax.annotate(c, (x0, y0), **kw)
                bb = t.get_window_extent(rend).expanded(1.04, 1.12)
                dxs = np.maximum(np.maximum(bb.x0 - pts[:, 0], pts[:, 0] - bb.x1), 0)
                dys = np.maximum(np.maximum(bb.y0 - pts[:, 1], pts[:, 1] - bb.y1), 0)
                dd = np.hypot(dxs, dys); own = dd[names.index(c)]
                nearest_ok = own <= np.delete(dd, names.index(c)).min() - 2      # its own dot is the closest
                if (ax.bbox.contains(bb.x0, bb.y0) and ax.bbox.contains(bb.x1, bb.y1) and nearest_ok
                        and not any(bb.overlaps(q) for q in blocked)):
                    blocked.append(bb); done = True
                    if dist >= 11 or (dist >= 7 and abs(dy) > 1):   # moved away: add a leader line
                        t.remove()
                        ax.annotate(c, (x0, y0), arrowprops=dict(arrowstyle="-", lw=0.6, color="0.45", shrinkA=0.5, shrinkB=3.5), **kw)
                    break
                t.remove()
            if done:
                break
    doms = _domains_present([domain(c) for c in s.index])
    hs = [plt.Line2D([], [], marker="o", ls="", ms=5, color=DC[x]) for x in doms]
    fig.legend(hs, [DL.get(x, x) for x in doms], loc="lower left", bbox_to_anchor=(0.10, 0.895), ncol=5, frameon=False,
               fontsize=7.5, handletextpad=0.25, columnspacing=1.0, handlelength=0.7, borderpad=0, borderaxespad=0)
    return save(fig, name)


# ---- Supplemental Fig. A1: gold-set precision and recall per category -------------------------------------------
def gold_set_categories(b, name="FigA1"):
    """One dot per category with >= 60 Qwen boxes in the gold set (size = boxes); the extremes named."""
    S.slide_size()
    fig, ax = plt.subplots(figsize=(S.SLIDE_W, S.SLIDE_H))
    for n, r in b.iterrows():
        ax.scatter(r.recall, r.precision, s=25 + r.qwen_boxes * 0.6, color="#5B7FA6", alpha=0.85, edgecolor="white",
                   linewidth=1, zorder=3)
    lab = set(b.nsmallest(6, "recall").index) | set(b.nsmallest(4, "precision").index) | set(b.nlargest(4, "qwen_boxes").index)
    for n in lab:
        r = b.loc[n]
        dx, dy, ha = {"box": (-8, 6, "right"), "paper": (0, 7, "center"), "basket": (-8, -3, "right"), "ball": (6, -12, "left"),
                      "bottle": (-8, 6, "right")}.get(n, (6, 4, "left"))
        ax.annotate(n, (r.recall, r.precision), xytext=(dx, dy), textcoords="offset points", fontsize=11, fontweight="bold", ha=ha)
    ax.set_xlabel("recall (found by Qwen / boxed by people)"); ax.set_ylabel("precision (kept by people)")
    ax.set_xlim(0.45, 1.02); ax.set_ylim(0.65, 1.01)
    ax.set_title("categories with ≥60 Qwen boxes; dot size = boxes", fontsize=12, color=S.MUTED, loc="left")
    S.bolden(fig)
    return save(fig, name, dpi=200, tight=True)


# ---- Supplemental Fig. A2: crowd precision of the rated categories ----------------------------------------------
def crowd_precision(t, name="FigA2"):
    """One row per rated category, highest precision first, three columns; 95% CI over crops; filled = in the main set."""
    S.apply(base=7.5)
    third = -(-len(t) // 3); parts = [t.iloc[k * third:(k + 1) * third] for k in range(3)]
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 9.0), sharex=True)
    for ax, p in zip(axs, parts):
        y = np.arange(len(p))
        for yi, r in zip(y, p.itertuples()):
            col = DC.get(r.domain, "#888888")
            ax.plot([r.ci_lo, r.ci_hi], [yi, yi], color=col, lw=0.9)
            ax.scatter(r.precision, yi, s=11, color=col if r.kept else "white", edgecolor=col, lw=0.9, zorder=3,
                       marker="o" if r.status != "passed, excluded (outdoor)" else "s")
        ax.axvline(.5, color="0.35", lw=0.8, ls="--"); ax.axvline(.7, color="0.6", lw=0.8, ls=":")
        ax.set_yticks(y, p.category, fontsize=6.5); ax.set_ylim(len(p), -1); ax.set_xlim(0, 1); ax.set_xticks([0, .5, 1], ["0", ".5", "1"])
        ax.tick_params(axis="y", length=0); ax.set_xlabel("crowd precision\n(95% CI over crops)", fontsize=7.5)
    fig.suptitle("filled: kept;  open circle: below .50;  open square: passed, outdoor (excluded)",
                 x=0.01, ha="left", fontsize=7.5, fontweight="normal")
    fig.tight_layout()
    return save(fig, name)


# ---- Supplemental Fig. A7: similarity to BabyView, per category -------------------------------------------------
def _ink(c, k=0.30):
    from matplotlib.colors import to_rgb
    return tuple((1 - k) * v for v in to_rgb(c))


def similarity_by_category(cw, name="FigA7"):
    """x = category (sorted within domain by its mean similarity over the four datasets), y = cosine between BabyView's
    and the other dataset's category means; facets = domains, width proportional to the number of categories."""
    from matplotlib.lines import Line2D
    DATASETS = ["vedb", "lvis", "imagenet", "things"]
    MARKER = {"vedb": "o", "lvis": "s", "imagenet": "^", "things": "D"}
    ROWS = [["animal", "food", "clothing", "furniture"], ["home decor", "container", "tool"],
            ["electronic device", "vehicle", "other"]]
    S.print_size()
    w = cw.pivot(index="category", columns="other", values="cosine")[DATASETS]
    w["domain"] = cw.drop_duplicates("category").set_index("category").domain
    w["mean"] = w[DATASETS].mean(axis=1)
    widths = [[(w.domain == x).sum() for x in r] for r in ROWS]
    span = max(sum(r) for r in widths) + 1.2 * (max(len(r) for r in ROWS) - 1)
    fig = plt.figure(figsize=(7.0, 8.6))
    outer = fig.add_gridspec(len(ROWS), 1, hspace=0.62, left=0.06, right=0.995, top=0.925, bottom=0.105)
    first = None
    for i, (r, wr) in enumerate(zip(ROWS, widths)):
        pad = span - sum(wr) - 1.2 * (len(r) - 1)                 # every category column has the same printed width
        g = outer[i].subgridspec(1, len(r) + 1, width_ratios=wr + [max(pad, 1e-3)], wspace=1.2 / np.mean(wr))
        for j, x in enumerate(r):
            ax = fig.add_subplot(g[0, j], sharey=first); first = first or ax
            s = w[w.domain == x].sort_values("mean", ascending=False); xs = np.arange(len(s))
            ax.vlines(xs, s[DATASETS].min(axis=1), s[DATASETS].max(axis=1), color=S.FAINT, lw=0.8, zorder=1)
            for k in DATASETS:
                ax.scatter(xs, s[k], s=11, marker=MARKER[k], color=C[k], edgecolor="white", linewidth=0.3,
                           zorder=3 if k == "vedb" else 2, label=S.DS_LABEL[k])
            ax.set_xticks(xs); ax.set_xticklabels(s.index, rotation=60, ha="right", rotation_mode="anchor", fontsize=6.3,
                                                  color=_ink(DC[x]))
            ax.tick_params(axis="x", length=0, pad=2); ax.set_xlim(-0.7, len(s) - 0.3)
            ax.set_title(f"{DL[x]} (n = {len(s)})", fontsize=8, loc="left", pad=3, color=_ink(DC[x]), fontweight="bold")
            ax.axhline(0, color=S.BASELINE, lw=0.5, zorder=0)
            if j == 0 and i == 1:
                ax.set_ylabel("Similarity to BabyView (cosine of category means)", fontsize=8)
            elif j > 0:
                ax.tick_params(axis="y", labelleft=False)
            ax.set_ylim(0, 1.0); ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_yticklabels(["0", ".25", ".50", ".75", "1"])
    handles = [Line2D([], [], ls="", marker=MARKER[k], color=C[k], markersize=4.5, label=S.DS_LABEL[k]) for k in DATASETS]
    fig.legend(handles=handles, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 1.0),
               title="BabyView compared with", title_fontsize=8, handletextpad=0.2, columnspacing=1.4)
    return save(fig, name)


# ---- Fig. 5 and Supplemental Fig. A12a: RDMs, agreement, domain clustering -------------------------------------
TOP = ["bv", "bv_real", "bv_depicted"]; BOT = ["vedb", "lvis", "things", "imagenet"]; KS = TOP + BOT
COL5 = {**C, "bv_real": "#8DB3E2", "bv_depicted": "#7B4FA0"}
NM5 = {**S.DS_NAME, "bv": "BabyView, all formats", "bv_real": "BabyView, real only", "bv_depicted": "BabyView, depicted only"}
SH5 = {**S.DS_NAME, "bv": "BabyView all", "bv_real": "BabyView real", "bv_depicted": "BabyView depicted"}


def _colorbar(fig, cax, fs=6.3):
    """Vertical percentile color bar: 100 = most dissimilar at the top."""
    cb = fig.colorbar(ScalarMappable(Normalize(0, 100), "viridis"), cax=cax, orientation="vertical")
    cb.set_ticks([0, 50, 100], labels=["0 least dissimilar", "50", "100 most dissimilar"])
    cb.ax.tick_params(labelsize=fs, length=2, pad=2); cb.outline.set_visible(False)
    cb.set_label("dissimilarity (percentile)", fontsize=fs, color=MUTED, labelpad=2)
    cb.ax.yaxis.set_label_position("left")
    return cb


def structure(R, order, have, A, num, dif, byd, name="Fig5"):
    """A: seven RDMs on the 150 categories in one order (gray: categories with < 30 depicted exemplars); B: RDM agreement
    (Spearman rho); C: overall domain clustering (Delta/SD: bar, +-1 SE; * BabyView all formats differs, dagger real only)
    and each domain's (Delta_d/SD: dots; byd = versions x domains, in KS order)."""
    S.print_size()
    n = len(order); doms = [domain(c) for c in order]
    starts = [0] + [i for i in range(1, n) if doms[i] != doms[i - 1]]; ends = starts[1:] + [n]; uds = [doms[a] for a in starts]
    W = 7.0; LAB, ST, g_ = 0.74, 0.07, 0.13
    sz = (W - LAB - 0.05 - 3 * g_) / 4
    y1 = 0.44; y2 = y1 + sz + 0.50; HA = y2 + sz + 0.12; HB = 3.10; H = HA + HB
    fig = plt.figure(figsize=(W, H)); fx = lambda x: x / W; fy = lambda y: 1 - y / H  # noqa: E731
    strip = ListedColormap([DC.get(d, "#BBBBBB") for d in uds]); sid = np.repeat(np.arange(len(uds)), np.diff(starts + [n]))
    vir = plt.get_cmap("viridis").copy(); vir.set_bad("#E6E6E6")
    sub_ = {"bv": "children's egocentric views", "bv_real": "real objects", "bv_depicted": f"toys, pictures, screens ({have.sum()} categories)",
            "vedb": "adults' egocentric views", "lvis": "curated: objects in everyday scenes", "things": "curated: object photographs",
            "imagenet": "curated: web images"}

    def panel(k, x0, y0, left):
        ax = fig.add_axes([fx(x0), fy(y0 + sz), fx(sz), sz / H])
        ax.imshow(np.ma.masked_invalid(percentile(R[k])), cmap=vir, vmin=0, vmax=1, interpolation="nearest")
        for a in starts[1:]:
            ax.axhline(a - .5, color="white", lw=0.3); ax.axvline(a - .5, color="white", lw=0.3)
        for a, b, d in zip(starts, ends, uds):
            if d != "other":
                ax.add_patch(plt.Rectangle((a - .5, a - .5), b - a, b - a, fill=False, ec=DC.get(d, MUTED), lw=1.3))
        ax.axis("off")
        for rect, img in (([x0 - ST - 0.02, y0, ST, sz], sid[:, None]), ([x0, y0 - 0.02 - ST, sz, ST], sid[None, :])):
            s_ = fig.add_axes([fx(rect[0]), fy(rect[1] + rect[3]), fx(rect[2]), rect[3] / H])
            s_.imshow(img, cmap=strip, aspect="auto", vmin=-.5, vmax=len(uds) - .5, interpolation="nearest"); s_.axis("off")
        if left:
            for a, b, d in zip(starts, ends, uds):
                fig.text(fx(x0 - ST - 0.06), fy(y0 + sz * ((a + b) / 2) / n), DL.get(d, d),
                         ha="right", va="center", fontsize=5.8, color=DC.get(d, MUTED), fontweight="bold")
        fig.text(fx(x0), fy(y0 - 0.23), NM5[k], fontsize=7.8, fontweight="bold", color=COL5[k], va="bottom")
        fig.text(fx(x0), fy(y0 - 0.11), sub_[k], fontsize=6.3, color=MUTED, va="bottom")

    for i, k in enumerate(TOP):
        panel(k, LAB + i * (sz + g_), y1, i == 0)
    for i, k in enumerate(BOT):
        panel(k, LAB + i * (sz + g_), y2, i == 0)
    xcb = LAB + 3 * (sz + g_) + 0.10
    cb_ax = fig.add_axes([fx(xcb + 0.18), fy(y1 + 0.72 * sz), fx(0.08), 0.72 * sz / H])
    _colorbar(fig, cb_ax)
    fig.text(fx(xcb), fy(y1 + 0.72 * sz + 0.10), "gray: categories with fewer\nthan 30 depicted exemplars", fontsize=5.8,
             color=MUTED, va="top")
    fig.text(fx(0.02), fy(0.06), "A", fontsize=12, fontweight="bold", va="top")

    # B: agreement triangle
    yb = HA + 0.10
    fig.text(fx(0.02), fy(yb), "B", fontsize=12, fontweight="bold", va="top")
    cell = 0.33; hx = LAB; hy = yb + 0.25
    ah = fig.add_axes([fx(hx), fy(hy + 6 * cell), fx(6 * cell), 6 * cell / H])
    Ah = A[1:, :-1]
    gm = ListedColormap(plt.get_cmap("Greys")(np.linspace(0.12, 0.85, 256)))
    # BabyView versions against each other share most of their exemplars: unshaded, muted italics
    wb = np.zeros_like(Ah, bool); wb[0, 0] = wb[1, 0] = wb[1, 1] = True
    ah.imshow(np.ma.masked_where(~np.isfinite(Ah) | wb, Ah), cmap=gm, vmin=0, vmax=1, interpolation="nearest")
    for i in range(6):
        for j in range(6):
            if np.isfinite(Ah[i, j]):
                ah.text(j, i, f"{Ah[i, j]:.2f}".lstrip("0"), ha="center", va="center", fontsize=7,
                        color=MUTED if wb[i, j] else ("white" if Ah[i, j] > .55 else INK), style="italic" if wb[i, j] else "normal")
    for a in range(1, 6):
        ah.axhline(a - .5, color="white", lw=0.8); ah.axvline(a - .5, color="white", lw=0.8)
    ah.set_yticks(range(6), [SH5[k].replace("BabyView ", "BabyView\n") for k in KS[1:]], fontsize=6.3, linespacing=1.0)
    ah.set_xticks(range(6), [SH5[k] for k in KS[:-1]], fontsize=6.3, rotation=40, ha="right", rotation_mode="anchor")
    ah.tick_params(length=0, pad=2); [sp.set_visible(False) for sp in ah.spines.values()]
    for t_, k_ in list(zip(ah.get_yticklabels(), KS[1:])) + list(zip(ah.get_xticklabels(), KS[:-1])):
        t_.set_color(COL5[k_]); t_.set_fontweight("bold")
    fig.text(fx(hx), fy(hy - 0.06), f"RDM agreement (Spearman ρ)\n150 categories (depicted only: {int(have.sum())})", fontsize=7.3,
             color=MUTED, va="bottom", linespacing=1.25)

    # C: overall clustering
    xC = LAB + 2 * (sz + g_); xR = LAB + 3 * (sz + g_) + sz
    fig.text(fx(xC - 0.55), fy(yb), "C", fontsize=12, fontweight="bold", va="top")
    ax = fig.add_axes([fx(xC), fy(hy + 6 * cell), fx(xR - xC), 6 * cell / H])
    e = num
    ax.bar(range(7), e.delta_sd, color=[COL5[k] for k in KS], width=0.72, alpha=0.55, zorder=1)
    ds_ = list(byd.columns); off = np.linspace(-0.27, 0.27, len(ds_))          # one dot per domain, same place in every bar
    for x_, d in zip(off, ds_):
        ax.scatter(np.arange(7) + x_, byd[d], s=8, color=DC.get(d, MUTED), edgecolor="white", linewidth=0.3, zorder=3)
    ax.errorbar(range(7), e.delta_sd, yerr=e.se, fmt="_", color=INK, ms=9, mew=1.1, lw=1.1, capsize=0, zorder=2)
    for j, k in enumerate(KS):
        mk = ""
        if k in BOT:
            for v, m in (("bv_all", "*"), ("bv_real", "†")):
                q = dif[(dif.version == v) & (dif.vs == k)].q
                mk += m if len(q) and q.iloc[0] < .05 else ""
        ax.text(j, 3.72, f"{e.delta_sd.iloc[j]:.2f}" + (f" {mk}" if mk else ""), ha="center", va="center", fontsize=6.2, color=INK)
    ax.set_xticks(range(7), [SH5[k].replace("BabyView ", "BabyView\n") for k in KS], fontsize=6.3)
    for t_, k_ in zip(ax.get_xticklabels(), KS):
        t_.set_color(COL5[k_]); t_.set_fontweight("bold")
    ax.set_ylim(0, 3.9); ax.set_yticks([0, 1, 2, 3]); ax.tick_params(axis="y", labelsize=6.3, length=2, pad=1)
    ax.tick_params(axis="x", length=0, pad=2)
    ax.set_ylabel("clustering (Δ/SD)", fontsize=7, labelpad=2)
    fig.text(fx(xC), fy(hy - 0.06), "Grouping by domain: all domains (bar, ±1 SE), each domain (dot)\n* differs from BabyView all (q < .05)", fontsize=6.6,
             color=MUTED, va="bottom", linespacing=1.25)
    return save(fig, name)


def _category_dots(ax, x, v, color, half, s=3.2):
    """One dot per category (values v) over the bar at x, spread sideways in a fixed order."""
    n = len(v); off = (np.argsort(np.random.default_rng(0).permutation(n)) + .5) / n * 2 - 1
    ax.scatter(x + off * half, v, s=s, color=color, edgecolor="white", linewidth=0.2, zorder=3, clip_on=False)


def clustering_by_domain(strength, dif, rows, cat, name="FigA12a"):
    """Each domain's clustering (Delta_g/SD, +-1 SE; dots: its categories, cat[dataset][domain]) in each dataset; * differs from BabyView all formats, dagger from
    BabyView real only (BH q < .05)."""
    S.print_size()
    sets = ["bv_all", "bv_real", "vedb", "lvis", "things", "imagenet"]
    nm = {"bv_all": NM5["bv"], "bv_real": NM5["bv_real"], **{k: NM5[k] for k in BOT}}
    col = {"bv_all": COL5["bv"], "bv_real": COL5["bv_real"], **{k: COL5[k] for k in BOT}}
    W, PH, LEG = 7.0, 1.30, 0.45; nr = int(np.ceil(len(rows) / 5)); H = LEG + nr * PH + 0.05
    fig = plt.figure(figsize=(W, H)); fx = lambda x: x / W; fy = lambda y: 1 - y / H  # noqa: E731
    fig.legend([plt.Rectangle((0, 0), 1, 1, color=col[k]) for k in sets], [nm[k] for k in sets], loc="upper left",
               bbox_to_anchor=(fx(0.95), fy(0.04)), ncol=6, frameon=False, fontsize=6.8, handlelength=1.0,
               handletextpad=0.4, columnspacing=1.1, borderaxespad=0)
    fig.text(fx(W - 0.05), fy(0.36), "dots: categories   * differs from BabyView, all formats; † from BabyView, real only (BH q < .05)",
             ha="right", va="bottom", fontsize=6.3, color=MUTED)
    x0 = 0.95; gb = 0.17; pw = (W - 0.05 - x0 - 4 * gb) / 5; ph = PH - 0.40   # plot edges at 0.95 and 6.95 in (as A12b)
    for i, r in enumerate(rows):
        rr, cc = divmod(i, 5)
        top_ = LEG + rr * PH + 0.20
        ax = fig.add_axes([fx(x0 + cc * (pw + gb)), fy(top_ + ph), fx(pw), ph / H])
        e = strength[strength.group == r].set_index("dataset").loc[sets]
        ax.bar(range(6), e.delta_sd, color=[col[k] for k in sets], width=0.82, alpha=0.4, zorder=1)
        for j, k in enumerate(sets):
            _category_dots(ax, j, cat[k][r], col[k], 0.33)
        ax.errorbar(range(6), e.delta_sd, yerr=e.se, fmt="_", color=INK, ms=6, mew=0.9, lw=0.9, capsize=0, zorder=4)
        ax.axhline(0, color=INK, lw=0.5, zorder=2)
        for j, k in enumerate(sets[2:], start=2):
            mk = ""
            for v, m in (("bv_all", "*"), ("bv_real", "†")):
                q = dif[(dif.version == v) & (dif.vs == k) & (dif.group == r)].q
                mk += m if len(q) and q.iloc[0] < .05 else ""
            if mk:
                ax.text(j, max(cat[k][r].max(), e.delta_sd[k] + e.se[k]) + 0.1, mk, ha="center", va="bottom", fontsize=7, color=INK)
        ax.set_ylim(-1, 4); ax.set_yticks([-1, 0, 1, 2, 3, 4]); ax.set_xlim(-0.6, 5.6); ax.set_xticks([])
        ax.tick_params(axis="y", labelsize=6.5, length=2, pad=1)
        if cc:
            ax.set_yticklabels([])
        else:
            ax.set_ylabel("clustering (Δ/SD)", fontsize=7, labelpad=2)
        ax.set_title(f"{DL.get(r, r)} ({int(e.n.iloc[0])})", fontsize=7.5, loc="left", pad=2, fontweight="bold", color=DC.get(r, MUTED))
    return save(fig, name)


# ---- Supplemental Fig. A12b: real objects only, per domain ----------------------------------------------------------
A12_EDGES = (0.95 / 7.0, 6.95 / 7.0)          # A12a and A12b share these plot edges (fractions of 7.0 in)


def real_only_by_domain(dr, sg, n_real, cat, name="FigA12b"):
    """Per-domain clustering on the real-object categories (+-1 bootstrap SE; dots: categories, cat[dataset][domain]). Stars: BabyView real vs each dataset
    (on the hatched bars: all formats vs real), BH across domains x comparisons."""
    import matplotlib.collections as mcoll
    import matplotlib.lines as mlines
    import matplotlib.patches as mpatches
    S.slide_size()
    doms = [d for d in S.DOMAIN_ORDER if d not in ("people", "other") and d in set(dr.domain)]
    ks = ["things", "imagenet", "lvis", "vedb_real", "bv_real", "bv"]; w = 0.135
    off = {k: (j - 2.5) * w for j, k in enumerate(ks)}
    lab = {"things": "THINGS", "imagenet": "ImageNet", "lvis": "LVIS", "vedb_real": "VEDB, real objects",
           "bv_real": "BabyView, real objects", "bv": "BabyView, all formats"}
    fig, ax = plt.subplots(figsize=(S.SLIDE_W, S.SLIDE_H))
    for k in ks:
        s = dr[dr.dataset == k].set_index("domain").reindex(doms); x = np.arange(len(doms)) + off[k]
        kw = dict(facecolor="white", edgecolor=C["bv"], lw=1.5, hatch="//", alpha=0.45) if k == "bv" else dict(color=C[k], alpha=0.4)
        ax.bar(x, s.delta_sd, w * 0.92, label=lab[k], **kw)
        for xi, d in zip(x, doms):
            _category_dots(ax, xi, cat[k][d], C[k], w * 0.36, s=2.6)
        ax.errorbar(x, s.delta_sd, yerr=s.se_sd, fmt="none", color=S.INK, capsize=0, lw=0.9, zorder=4)
        pair = {"things": "bv_real - things", "imagenet": "bv_real - imagenet", "lvis": "bv_real - lvis",
                "vedb_real": "bv_real - vedb_real", "bv": "bv - bv_real"}.get(k)
        if pair:
            st = sg[sg.pair == pair].set_index("domain").reindex(doms).stars.fillna("")
            for xi, hi, t in zip(x, np.maximum(s.delta_sd + s.se_sd, [cat[k][d].max() for d in doms]), st):
                if t and t != "n.s.":
                    ax.text(xi, hi + .04, t, ha="center", va="bottom", fontsize=7.5, fontweight="bold")
    ax.set_xticks(range(len(doms)), [DL[d] for d in doms], rotation=30, ha="right", rotation_mode="anchor")
    for tk, d in zip(ax.get_xticklabels(), doms):
        tk.set_color(DC[d]); tk.set_fontweight("bold")
    ax.set_ylabel("domain clustering (Δ / SD)"); ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=10); ax.set_ylim(-1, 4.6)
    ax.set_yticks([-1, 0, 1, 2, 3, 4]); ax.axhline(0, color=S.INK, lw=0.5, zorder=2)
    fig.tight_layout()
    S.bolden(fig)
    # print size: 7.0 x 2.3 in, the A12 edges, legend in one row above the plot
    old = ax.get_legend(); h, labels = ax.get_legend_handles_labels(); old.remove()
    fig.set_size_inches(7.0, 2.30)
    for t in ax.get_xticklabels():
        t.set_fontsize(7); t.set_fontweight("bold")
    for t in ax.get_yticklabels():
        t.set_fontsize(6.5); t.set_fontweight("normal")
    ax.yaxis.label.set_fontsize(7); ax.yaxis.label.set_fontweight("normal"); ax.yaxis.labelpad = 2
    for tx in ax.texts:
        tx.set_fontsize(6.5)
    ax.tick_params(length=2, width=0.6, pad=1)
    for s_ in ax.spines.values():
        s_.set_linewidth(0.6)
    for a in ax.get_children():
        if isinstance(a, mlines.Line2D):
            a.set_linewidth(min(a.get_linewidth(), 0.8)); m = a.get_marker()
            if m == "_":
                a.set_markersize(3); a.set_markeredgewidth(0.7)
            elif m not in (None, "None", "", " "):
                a.set_markersize(4); a.set_markeredgewidth(0.4)
        elif isinstance(a, mcoll.LineCollection):
            a.set_linewidth(0.7)
        elif isinstance(a, mpatches.Rectangle) and a.get_hatch():
            a.set_linewidth(0.8)
    W, H = fig.get_size_inches(); l, r = A12_EDGES
    ax.set_position([l, 0.62 / H, r - l, (H - 0.30 - 0.62) / H])
    fig.legend(h, labels, loc="upper left", bbox_to_anchor=(l, 1 - 0.04 / H), ncol=6, frameon=False,
               prop=dict(size=6.8, weight="normal"), borderaxespad=0, columnspacing=1.0, handletextpad=0.3, handlelength=1.4)
    return save(fig, name, dpi=200)


# ---- Fig. 4 and Supplemental Fig. A13: BabyView RDMs over the open-vocabulary categories ------------------------
OTHER_COL, OTHER_TXT = "#D9C9A3", "#9C8B66"
OTHER_SUB = {"toys": "toys", "household": "household items", "furniture_rooms": "parts of buildings",
             "outside": "outdoors and plants", "body_parts": "body parts"}
OTHER_ORDER = ["toys", "household items", "parts of buildings", "outdoors and plants", "body parts", "misc."]


def display_blocks(cats, rdm_for_order):
    """Order categories by THINGS-27 domain ("other" split for display by Qwen's hierarchy), average linkage within
    each block on `rdm_for_order`. Returns the order (indices), the display block of each category and the domains."""
    from scipy.cluster.hierarchy import leaves_list, linkage
    from scipy.spatial.distance import squareform
    from .data import QWEN_DOMAIN
    dom = {c: domain(c) for c in cats}
    disp = {c: (dom[c] if dom[c] != "other" else "other:" + OTHER_SUB.get(QWEN_DOMAIN.get(c, ""), "misc.")) for c in cats}
    mains = [d for d in S.DOMAIN_ORDER if d in set(dom.values()) and d not in ("other", "people")] + \
            [d for d in ("people",) if d in set(dom.values())]
    mains += [d for d in sorted(set(dom.values())) if d not in mains and d != "other"]
    dorder = mains + ["other:" + s_ for s_ in OTHER_ORDER if "other:" + s_ in set(disp.values())]
    order = []
    for d in dorder:
        ix = [i for i, c in enumerate(cats) if disp[c] == d]
        if len(ix) > 2:
            ix = [ix[j] for j in leaves_list(linkage(squareform(rdm_for_order[np.ix_(ix, ix)], checks=False), "average"))]
        order += ix
    return order, disp, dom, mains


def _spread(ys, gap, lo, hi, iters=200):
    ys = np.array(ys, float)
    for _ in range(iters):
        moved = False
        for j in range(1, len(ys)):
            if ys[j] - ys[j - 1] < gap:
                d_ = (gap - (ys[j] - ys[j - 1])) / 2; ys[j - 1] -= d_; ys[j] += d_; moved = True
        ys = np.clip(ys, lo, hi)
        if not moved:
            break
    return ys


def rdm_all_categories(D, oc, dsp, nb, name="Fig4"):
    """Fig. 4: BabyView RDM (all formats) over the 795 categories, in display-block order; the most frequent categories
    of each block named at the right."""
    S.print_size()
    n = len(oc)
    starts = [0] + [i for i in range(1, n) if dsp[i] != dsp[i - 1]]; ends = starts[1:] + [n]; uds = [dsp[a] for a in starts]
    W, H = 7.0, 5.65; S0, X0, Y0 = 4.55, 1.45, 0.50
    fig = plt.figure(figsize=(W, H)); fx = lambda x: x / W; fy = lambda y: 1 - y / H  # noqa: E731
    col = lambda d: DC.get(d, OTHER_COL) if not d.startswith("other:") else OTHER_COL  # noqa: E731
    ax = fig.add_axes([fx(X0), fy(Y0 + S0), fx(S0), S0 / H])
    ax.imshow(percentile(D), cmap="viridis", vmin=0, vmax=1, interpolation="nearest")
    for a in starts[1:]:
        ax.axhline(a - .5, color="white", lw=0.4); ax.axvline(a - .5, color="white", lw=0.4)
    for a, b, d in zip(starts, ends, uds):
        ax.add_patch(plt.Rectangle((a - .5, a - .5), b - a, b - a, fill=False, ec=col(d), lw=1.2 if not d.startswith("other:") else 0.8))
    ax.axis("off")
    strip = ListedColormap([col(d) for d in uds]); sid = np.repeat(np.arange(len(uds)), np.diff(starts + [n]))
    ST = 0.08
    for rect, img in (([X0 - ST - 0.02, Y0, ST, S0], sid[:, None]), ([X0, Y0 - 0.02 - ST, S0, ST], sid[None, :])):
        a_ = fig.add_axes([fx(rect[0]), fy(rect[1] + rect[3]), fx(rect[2]), rect[3] / H])
        a_.imshow(img, cmap=strip, aspect="auto", vmin=-.5, vmax=len(uds) - .5, interpolation="nearest"); a_.axis("off")
    for a, b, d in zip(starts, ends, uds):
        nm_ = (d.split(":", 1)[1] if d.startswith("other:") else DL.get(d, d))
        fig.text(fx(X0 - ST - 0.07), fy(Y0 + S0 * ((a + b) / 2) / n), f"{nm_} ({b - a})", ha="right", va="center",
                 fontsize=6.5 if d.startswith("other:") else 7, color=col(d) if not d.startswith("other:") else OTHER_TXT,
                 fontweight="bold", style="italic" if d.startswith("other:") else "normal")
    no = int(sum(d.startswith("other") for d in dsp)); y_a = Y0 + S0 * (n - no) / n; y_b = Y0 + S0
    fig.add_artist(plt.Line2D([fx(0.20), fx(0.15), fx(0.15), fx(0.20)], [fy(y_a + 0.02), fy(y_a + 0.02), fy(y_b - 0.02), fy(y_b - 0.02)],
                              color=OTHER_TXT, lw=0.7))
    fig.text(fx(0.10), fy((y_a + y_b) / 2), f"other ({no})", rotation=90, ha="center", va="center", fontsize=7,
             color=OTHER_TXT, fontweight="bold")
    lab = []                                       # the most frequent of each block, about one per 16 categories
    for a, b, d in zip(starts, ends, uds):
        k = max(1, int(round((b - a) / 16)))
        for i in sorted(range(a, b), key=lambda i: -nb[i])[:k]:
            lab.append((i, oc[i], col(d) if not d.startswith("other:") else OTHER_TXT))
    lab.sort()
    ys = _spread([Y0 + S0 * (i + .5) / n for i, _, _ in lab], 0.088, Y0, Y0 + S0)
    for (i, c, cc), yl in zip(lab, ys):
        y_ = Y0 + S0 * (i + .5) / n
        fig.add_artist(plt.Line2D([fx(X0 + S0 + 0.02), fx(X0 + S0 + 0.10), fx(X0 + S0 + 0.16)], [fy(y_), fy(y_), fy(yl)],
                                  color="0.6", lw=0.4))
        fig.text(fx(X0 + S0 + 0.18), fy(yl), c, fontsize=5.6, color=cc, va="center")
    fig.text(fx(X0), fy(Y0 - 0.17), f"BabyView, all formats: all {n} categories", fontsize=9.5, fontweight="bold",
             color=C["bv"], va="bottom")
    cb_ax = fig.add_axes([fx(X0 + S0 / 2 - 0.9), fy(Y0 + S0 + 0.32), fx(1.8), 0.07 / H])
    cb = fig.colorbar(ScalarMappable(Normalize(0, 100), "viridis"), cax=cb_ax, orientation="horizontal")
    cb.set_ticks([0, 50, 100]); cb.ax.tick_params(labelsize=6.3, length=2, pad=1); cb.outline.set_visible(False)
    cb.ax.text(-0.03, 0.5, "most similar", transform=cb.ax.transAxes, ha="right", va="center", fontsize=6.3)
    cb.ax.text(1.03, 0.5, "least similar", transform=cb.ax.transAxes, ha="left", va="center", fontsize=6.3)
    cb.set_label("distance (percentile)", fontsize=6.3, color=MUTED, labelpad=2)
    return save(fig, name, dpi=400)


def rdm_by_format(A, Dd, oc, dsp, nd_order, have, name="FigA13"):
    """Supplemental Fig. A13: BabyView RDMs, all formats and depicted only, on the categories with >= 30 depicted
    exemplars, in one order; example categories named at the right."""
    S.print_size()
    n = len(oc)
    starts = [0] + [i for i in range(1, n) if dsp[i] != dsp[i - 1]]; ends = starts[1:] + [n]; uds = [dsp[a] for a in starts]
    col = lambda d: OTHER_COL if d.startswith("other:") else DC.get(d, OTHER_COL)  # noqa: E731
    tcol = lambda d: OTHER_TXT if d.startswith("other:") else DC.get(d, OTHER_COL)  # noqa: E731
    k_ = 2; LAB, GAP = 1.05, 0.12; W, RL = 7.0, 0.72; Sz = (W - LAB - RL - (k_ - 1) * GAP) / k_
    Y0 = 0.50; H = Y0 + Sz + 0.62
    fig = plt.figure(figsize=(W, H)); fx = lambda x: x / W; fy = lambda y: 1 - y / H  # noqa: E731
    vir = plt.get_cmap("viridis").copy(); vir.set_bad("#E6E6E6")
    strip = ListedColormap([col(d) for d in uds]); sid = np.repeat(np.arange(len(uds)), np.diff(starts + [n]))
    pan = [(A, "All formats", C["bv"], "toys, pictures, screens, real objects"),
           (Dd, "Depicted only", "#7B4FA0", "toys, pictures and screens")]
    for j, (Dm, title, tc, sub) in enumerate(pan):
        x0 = LAB + j * (Sz + GAP)
        ax = fig.add_axes([fx(x0), fy(Y0 + Sz), fx(Sz), Sz / H])
        ax.imshow(np.ma.masked_invalid(percentile(Dm)), cmap=vir, vmin=0, vmax=1, interpolation="nearest")
        for a in starts[1:]:
            ax.axhline(a - .5, color="white", lw=0.3); ax.axvline(a - .5, color="white", lw=0.3)
        for a, b, d in zip(starts, ends, uds):
            ax.add_patch(plt.Rectangle((a - .5, a - .5), b - a, b - a, fill=False, ec=col(d), lw=0.9 if not d.startswith("other:") else 0.6))
        ax.axis("off")
        st = fig.add_axes([fx(x0), fy(Y0 - 0.02), fx(Sz), 0.06 / H])
        st.imshow(sid[None, :], cmap=strip, aspect="auto", vmin=-.5, vmax=len(uds) - .5, interpolation="nearest"); st.axis("off")
        fig.text(fx(x0), fy(Y0 - 0.25), f"BabyView, {title.lower()}", fontsize=8, fontweight="bold", color=tc, va="bottom")
        fig.text(fx(x0), fy(Y0 - 0.10), sub, fontsize=6.3, color=MUTED, va="bottom")
    sl = fig.add_axes([fx(LAB - 0.08), fy(Y0 + Sz), fx(0.06), Sz / H])
    sl.imshow(sid[:, None], cmap=strip, aspect="auto", vmin=-.5, vmax=len(uds) - .5, interpolation="nearest"); sl.axis("off")
    yl_ = np.array([Y0 + Sz * ((a + b) / 2) / n for a, b in zip(starts, ends)])
    for _ in range(200):                           # spread the block labels (no clipping)
        mv = False
        for j in range(1, len(yl_)):
            if yl_[j] - yl_[j - 1] < 0.095:
                d_ = (0.095 - (yl_[j] - yl_[j - 1])) / 2; yl_[j - 1] -= d_; yl_[j] += d_; mv = True
        if not mv:
            break
    for (a, b, d), yy in zip(zip(starts, ends, uds), yl_):
        nm = d.split(":", 1)[1] if d.startswith("other:") else DL.get(d, d)
        fig.text(fx(LAB - 0.12), fy(yy), f"{nm} ({b - a})", ha="right", va="center",
                 fontsize=5.6 if d.startswith("other:") else 6.2, color=tcol(d), fontweight="bold",
                 style="italic" if d.startswith("other:") else "normal")
    no = int(sum(x.startswith("other") for x in dsp)); ya = Y0 + Sz * (n - no) / n; yb = Y0 + Sz
    fig.add_artist(plt.Line2D([fx(0.13), fx(0.09), fx(0.09), fx(0.13)], [fy(ya + .01), fy(ya + .01), fy(yb - .01), fy(yb - .01)], color=OTHER_TXT, lw=0.6))
    fig.text(fx(0.05), fy((ya + yb) / 2), f"other ({no})", rotation=90, ha="center", va="center", fontsize=6.2, color=OTHER_TXT, fontweight="bold")
    xr = LAB + k_ * Sz + (k_ - 1) * GAP; lab = []
    for a, b, d in zip(starts, ends, uds):
        k = max(1, int(round((b - a) / 30)))
        for i in sorted([i for i in range(a, b) if have[i]], key=lambda i: -nd_order[i])[:k]:
            lab.append((i, oc[i], tcol(d)))
    lab.sort()
    ys = _spread([Y0 + Sz * (i + .5) / n for i, _, _ in lab], 0.078, Y0, Y0 + Sz, iters=300)
    for (i, c, cc), yl in zip(lab, ys):
        y_ = Y0 + Sz * (i + .5) / n
        fig.add_artist(plt.Line2D([fx(xr + .02), fx(xr + .08), fx(xr + .13)], [fy(y_), fy(y_), fy(yl)], color="0.6", lw=0.4))
        fig.text(fx(xr + .15), fy(yl), c, fontsize=5.3, color=cc, va="center")
    cb_ax = fig.add_axes([fx(LAB + Sz + GAP / 2 - 0.8), fy(Y0 + Sz + 0.30), fx(1.6), 0.06 / H])
    cb = fig.colorbar(ScalarMappable(Normalize(0, 100), "viridis"), cax=cb_ax, orientation="horizontal")
    cb.set_ticks([0, 50, 100]); cb.ax.tick_params(labelsize=6, length=2, pad=1); cb.outline.set_visible(False)
    cb.ax.text(-0.03, 0.5, "most similar", transform=cb.ax.transAxes, ha="right", va="center", fontsize=6)
    cb.ax.text(1.03, 0.5, "least similar", transform=cb.ax.transAxes, ha="left", va="center", fontsize=6)
    cb.set_label("distance (percentile)", fontsize=6, color=MUTED, labelpad=1)
    fig.text(fx(xr), fy(Y0 + Sz + 0.30), f"both: the same {n} categories,\nsame order", fontsize=5.8, color=MUTED, va="center", ha="right")
    return save(fig, name)


# ---- Supplemental Fig. A14: individual children -------------------------------------------------------------------
def children_rdms(full, kids, frames, cats, name="FigA14"):
    """One RDM per child, on the main set in BabyView's pooled order; gray = fewer than 5 of that child's detections."""
    from .style import SLIDE_W
    ncol = 6; nrow = int(np.ceil(len(kids) / ncol))
    fig, axs = plt.subplots(nrow, ncol, figsize=(SLIDE_W, SLIDE_W * nrow / ncol * 1.08))
    doms = [domain(c) for c in cats]; starts = [0] + [q for q in range(1, len(cats)) if doms[q] != doms[q - 1]]
    for ax in axs.flat:
        ax.axis("off")
    cm = plt.get_cmap("viridis").copy(); cm.set_bad("#d9d9d9")
    for k, (ax, s) in enumerate(zip(axs.flat, kids), 1):
        P = percentile(full[s]); np.fill_diagonal(P, 0)
        ax.imshow(np.ma.masked_invalid(P), cmap=cm, vmin=0, vmax=1, interpolation="nearest")
        for a in starts[1:]:
            ax.axhline(a - .5, color="white", lw=0.5); ax.axvline(a - .5, color="white", lw=0.5)
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"child {k} · {frames[s] / 1000:.0f}k frames", fontsize=9, pad=3)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.01, wspace=0.08, hspace=0.22)
    S.bolden(fig, 1.0)
    return save(fig, name, dpi=200, tight=True)
