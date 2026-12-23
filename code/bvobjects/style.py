"""Figure style: Lato, one color per dataset, one per THINGS-27 domain, one per visual format."""
from pathlib import Path

import matplotlib
import matplotlib.axis
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONTS = Path(__file__).resolve().parent / "fonts"
for _f in FONTS.glob("*.ttf"):
    font_manager.fontManager.addfont(str(_f))

INK, MUTED, FAINT, BASELINE = "#222222", "#6a6a6a", "#d9d9d9", "#9e9e9e"
MUTED2 = "#6B6B6B"
# Datasets: first-person datasets saturated (BabyView blue, VEDB rust), curated datasets in slate neutrals, so no
# dataset color is close to a domain color.
DS_COLOR = {"bv": "#1F5CA8", "bv_real": "#1F5CA8", "vedb": "#C2511F", "vedb_real": "#C2511F",
            "things": "#29343F", "imagenet": "#4E5966", "lvis": "#75828F"}
DS_LABEL = {"bv": "BabyView", "bv_real": "BabyView (real)", "vedb": "VEDB", "vedb_real": "VEDB (real)",
            "things": "THINGS", "imagenet": "ImageNet", "lvis": "LVIS"}
DS_NAME = {"bv": "BabyView", "vedb": "VEDB", "things": "THINGS", "lvis": "LVIS", "imagenet": "ImageNet"}
# THINGS-27 domains with >= 5 main-set categories, in the manuscript's order
DOMAIN_ORDER = ["animal", "food", "clothing", "furniture", "home decor", "container", "tool", "electronic device",
                "vehicle", "people", "other"]


class _Fallback(dict):
    """Unknown domains (e.g. the one-member "other:<category>" domains) fall back to "other"."""
    def __missing__(self, k):
        return dict.__getitem__(self, "other")


DOMAIN_COLOR = _Fallback({"animal": "#4DB8A8", "food": "#E8A54C", "clothing": "#9B7EC8", "furniture": "#6BAB7A",
                          "home decor": "#D97B9E", "container": "#C9A227", "tool": "#A4C639",
                          "electronic device": "#E87A5F", "vehicle": "#6BA3D5", "people": "#E8C44C", "other": "#D8C7A0"})
DOMAIN_LABEL = _Fallback({d: d for d in DOMAIN_ORDER})
FMT_COLOR = {"real": "#cfcfcf", "toy": "#7E57C2", "picture": "#26A69A", "screen": "#F9A825"}

_patched = False


def _bold_legend(orig):
    def legend(self, *args, **kw):
        prop = dict(kw.pop("prop", {}) or {})
        prop.setdefault("weight", "bold")
        prop.setdefault("size", kw.pop("fontsize", plt.rcParams["legend.fontsize"]))
        return orig(self, *args, prop=prop, **kw)
    return legend


def apply(base=10):
    """Lato; bold axis labels, tick labels and legend text; no grid lines; light spines."""
    global _patched
    plt.rcParams.update({
        "font.family": "Lato", "font.size": base, "axes.titlesize": base + 1, "axes.titleweight": "bold",
        "axes.labelsize": base + 1, "axes.labelweight": "bold", "figure.titlesize": base + 2,
        "figure.titleweight": "bold", "xtick.labelsize": base - 1, "ytick.labelsize": base - 1,
        "legend.fontsize": base - 1, "legend.frameon": False,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#444444",
        "axes.labelcolor": INK, "text.color": INK, "xtick.color": "#444444", "ytick.color": "#444444",
        "axes.grid": False, "pdf.fonttype": 42, "svg.fonttype": "none", "savefig.dpi": 300, "figure.facecolor": "white",
    })
    if not _patched:
        matplotlib.axes.Axes.legend = _bold_legend(matplotlib.axes.Axes.legend)
        _tick_init = matplotlib.axis.Tick.__init__

        def tick_init(self, *a, **k):                    # bold tick labels (no rcParam for tick label weight)
            _tick_init(self, *a, **k); self.label1.set_fontweight("bold"); self.label2.set_fontweight("bold")
        matplotlib.axis.Tick.__init__ = tick_init
        _grid = matplotlib.axes.Axes.grid                # no grid lines in any figure
        matplotlib.axes.Axes.grid = lambda self, visible=None, which="major", axis="both", **kw: _grid(self, False, which=which, axis=axis)
        matplotlib.figure.Figure.legend = _bold_legend(matplotlib.figure.Figure.legend)
        _patched = True


def print_size():
    """Figures drawn at the size printed (7.0 in wide): text 6-9 pt."""
    apply()
    plt.rcParams.update({"font.size": 8, "axes.labelsize": 8.5, "axes.titlesize": 9, "xtick.labelsize": 7.5,
                         "ytick.labelsize": 7.5, "legend.fontsize": 7.5, "axes.linewidth": 0.7, "xtick.major.width": 0.6,
                         "ytick.major.width": 0.6, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titleweight": "bold", "axes.labelweight": "normal"})


# Three SI figures (A1, A12b, A14) were first drawn at slide size (9.4 x 5.6 in), enlarged and bolded at save time,
# and scaled down in LaTeX; they are drawn the same way here.
SLIDE_W, SLIDE_H, TEXT_SCALE = 9.4, 5.6, 1.3


def slide_size():
    apply()
    plt.rcParams.update({"font.size": 14, "axes.titlesize": 15, "axes.labelsize": 14, "xtick.labelsize": 12,
                         "ytick.labelsize": 12, "legend.fontsize": 12})


def bolden(fig, scale=TEXT_SCALE):
    """Enlarge all text by `scale`; bold tick labels, axis labels, titles and legends; tight layout."""
    from matplotlib.text import Text
    for t in fig.findobj(Text):
        if t.get_text():
            t.set_fontsize(t.get_fontsize() * scale)
    for ax in fig.axes:
        for t in ax.get_xticklabels() + ax.get_yticklabels() + [ax.xaxis.label, ax.yaxis.label, ax.title,
                                                                 ax._left_title, ax._right_title]:
            t.set_fontweight("bold")
        leg = ax.get_legend()
        if leg:
            for t in leg.get_texts():
                t.set_fontweight("bold")
    for leg in fig.legends:
        for t in leg.get_texts():
            t.set_fontweight("bold")
    if not fig.get_constrained_layout():
        fig.tight_layout()


def stars(q):
    return "***" if q < .001 else "**" if q < .01 else "*" if q < .05 else ""
