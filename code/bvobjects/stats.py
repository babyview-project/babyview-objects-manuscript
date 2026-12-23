"""The measures and tests the notebooks use (Methods).

RDM: each dataset's category means are z-scored per dimension over the categories compared, then cosine distances.
Domain clustering, Delta/SD: (mean distance between categories of different domains - mean distance within a domain)
/ SD of all distances; per domain g: (mean distance from g's categories to all others - mean within g) / SD.
Uncertainty: categories resampled within domains (each domain keeps its size); pairs of a category with its own copy
are left out. Two-sided bootstrap p = 2 x the smaller share of draws on either side of 0 (at least 2 / draws).
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats as st
from scipy.spatial.distance import pdist, squareform


# ---- long tail ------------------------------------------------------------------------------------------------------
def power_law(v):
    """Least-squares line through log(value) against log(rank): returns alpha (minus the slope) and R^2 on the log scale."""
    v = np.sort(np.asarray(v, float)[np.asarray(v) > 0])[::-1]
    x, y = np.log(np.arange(1, len(v) + 1)), np.log(v)
    s, i = np.polyfit(x, y, 1)
    yh = s * x + i
    return -s, 1 - ((y - yh) ** 2).sum() / ((y - y.mean()) ** 2).sum()


# ---- RDMs -----------------------------------------------------------------------------------------------------------
def zrows(X):
    """z-score each dimension over the categories (rows)."""
    return (X - X.mean(0)) / (X.std(0) + 1e-10)


def rdm(means, cats=None):
    """Cosine-distance RDM (square) of category means (DataFrame indexed by category, or an array)."""
    X = (means.loc[cats] if cats is not None else means)
    X = np.asarray(X, float)
    return squareform(pdist(zrows(X), "cosine"))


def percentile(D):
    """Each distance as a percentile of the RDM's own off-diagonal distances (NaN stays NaN); diagonal 0."""
    ok = np.isfinite(D); iu = np.triu_indices(len(D), 1); v = np.sort(D[iu][ok[iu]])
    P = np.where(ok, np.searchsorted(v, np.nan_to_num(D)) / len(v), np.nan)
    d = np.isfinite(D).any(1); P[np.diag_indices(len(D))] = np.where(d, 0, np.nan)
    return P


def spearman_upper(A, B):
    """Spearman rho between the upper triangles of two RDMs, over the pairs both have."""
    iu = np.triu_indices(len(A), 1); x, y = A[iu], B[iu]; ok = np.isfinite(x) & np.isfinite(y)
    return st.spearmanr(x[ok], y[ok]).statistic


# ---- domain clustering ----------------------------------------------------------------------------------------------
def dsd(D, g, ix=None):
    """Overall Delta/SD of RDM D for group labels g; ix = a bootstrap draw of category indices."""
    g = np.asarray(g); ix = np.arange(len(g)) if ix is None else ix
    i, j = np.triu_indices(len(ix), 1); a, b = ix[i], ix[j]; ok = a != b
    same = g[a][ok] == g[b][ok]; x = D[a[ok], b[ok]]
    return (x[~same].mean() - x[same].mean()) / x.std()


def dsd_raw(D, g, ix=None):
    """Delta (not divided by the SD)."""
    g = np.asarray(g); ix = np.arange(len(g)) if ix is None else ix
    i, j = np.triu_indices(len(ix), 1); a, b = ix[i], ix[j]; ok = a != b
    same = g[a][ok] == g[b][ok]; x = D[a[ok], b[ok]]
    return x[~same].mean() - x[same].mean()


def group_dsd(D, g, groups, ix=None):
    """Delta_g/SD for each group in `groups`."""
    g = np.asarray(g); n = len(g); ix = np.arange(n) if ix is None else ix
    Dm = D[np.ix_(ix, ix)]; gg = g[ix]
    valid = np.triu(np.ones((n, n), bool), 1) & (ix[:, None] != ix[None, :])
    sd = Dm[valid | valid.T].std(); res = []
    for k in groups:
        a = gg == k; w = valid & a[:, None] & a[None, :]; b = a[:, None] & ~a[None, :]
        res.append((Dm[b].mean() - Dm[w].mean()) / sd if w.any() and b.any() else np.nan)
    return np.array(res)


def category_dsd(D, g, groups):
    """Each category's share of its group's Delta_g/SD: its mean distance to the other groups' categories minus its mean
    distance to its own group's, divided by the RDM's SD. The mean over a group's categories is group_dsd."""
    g = np.asarray(g); sd = D[~np.eye(len(g), dtype=bool)].std(); res = {}
    for k in groups:
        a, b = np.flatnonzero(g == k), np.flatnonzero(g != k)
        res[k] = np.array([(D[i, b].mean() - D[i, a[a != i]].mean()) / sd for i in a])
    return res


def draws(g, n, rng):
    """n bootstrap draws of category indices, resampled within each group (groups in sorted order)."""
    g = np.asarray(g); by = [np.flatnonzero(g == s) for s in sorted(set(g))]
    return [np.concatenate([rng.choice(v, len(v)) for v in by]) for _ in range(n)]


def p_boot(x):
    """Two-sided bootstrap p of a difference (draws in x), at least 2 / len(x)."""
    x = np.asarray(x); return max(2 * min((x <= 0).mean(), (x >= 0).mean()), 2 / len(x))


def p_perm(null, obs):
    """One-sided permutation p, (1 + #null >= obs) / (1 + #null), per column."""
    return (1 + (null >= obs).sum(0)) / (len(null) + 1)


def bh(p):
    """Benjamini-Hochberg q-values."""
    p = np.asarray(p, float); o = np.argsort(p); q = p[o] * len(p) / np.arange(1, len(p) + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]; res = np.empty_like(q); res[o] = np.minimum(q, 1); return res


# ---- equivalence, noninferiority and Bayes factors (Methods, "Statistical inference") --------------------------------
def se_from_ci(lo, hi):
    """Standard error implied by a 95% interval (normal approximation)."""
    return (hi - lo) / 3.92


def p_equivalence(est, se, margin, df=np.inf):
    """Two one-sided tests of |effect| < margin: the larger of the two p values."""
    t = st.t(df)
    return max(t.sf((est + margin) / se), t.cdf((est - margin) / se))


def p_noninferior(est, se, margin):
    """One-sided p of the hypothesis that the effect is at or below -margin."""
    return st.norm.sf((est + margin) / se)


def bf01_correlation(r, n, kappa=1.0):
    """Bayes factor for no correlation against a stretched beta(1/kappa, 1/kappa) prior on it (kappa = 1: uniform)."""
    from scipy.integrate import quad
    from scipy.special import hyp2f1
    prior = st.beta(1 / kappa, 1 / kappa, loc=-1, scale=2)
    like = lambda q: (1 - q * q) ** ((n - 1) / 2) * (1 - q * r) ** (1.5 - n) * hyp2f1(.5, .5, n - .5, (1 + q * r) / 2)  # noqa: E731
    return like(0.0) / quad(lambda q: like(q) * prior.pdf(q), -1, 1, points=[r], limit=200)[0]


# ---- age models -----------------------------------------------------------------------------------------------------
def add_age(df):
    """aw = age minus the child's mean age, ab = the child's mean age minus the grand mean (both in years)."""
    mu = df.groupby("unit").age.transform("mean")
    df["aw"] = (df.age - mu) / 12; df["ab"] = (mu - df.age.mean()) / 12
    return df


def mixed(df, y, extra=""):
    """y ~ aw + ab (+ extra) with a random intercept and a random within-child age slope per child (REML; intercept only if
    the slope model does not converge). y is standardized for the fit; the slope is returned per year in y's units."""
    d = df.dropna(subset=[y]).copy()
    sd = d[y].std(); d["_y"] = (d[y] - d[y].mean()) / sd
    f = "_y ~ aw + ab" + extra
    for re in ("~aw", None):
        try:
            m = smf.mixedlm(f, d, groups=d.unit, re_formula=re).fit(reml=True, method=["lbfgs", "powell"])
            if not m.converged and re is not None:
                continue
            b, se = m.params["aw"], m.bse["aw"]
            return dict(slope=b * sd, lo=(b - 1.96 * se) * sd, hi=(b + 1.96 * se) * sd, p=m.pvalues["aw"],
                        between=m.params["ab"] * sd, p_between=m.pvalues["ab"], re="slope" if re else "intercept",
                        n=len(d), children=d.unit.nunique())
        except Exception:
            continue
    return dict(slope=np.nan, n=len(d), children=d.unit.nunique(), re="failed")


def child_fe(df, y):
    """Within-child OLS slope of y on age (child-demeaned; per month), SE clustered by child."""
    d = df.dropna(subset=[y])
    d = d[d.groupby("unit").unit.transform("size") >= 2]
    yy = d[y] - d.groupby("unit")[y].transform("mean"); x = d.age - d.groupby("unit").age.transform("mean")
    b = (x * yy).sum() / (x * x).sum(); e = yy - b * x
    g = (x * e).groupby(d.unit).sum(); G = len(g)
    se = np.sqrt((g ** 2).sum() * G / (G - 1)) / (x * x).sum()
    return b, se, 2 * st.t.sf(abs(b / se), G - 1)


def median_ci(v, rng, n=10_000):
    """Median and 95% bootstrap CI."""
    bs = np.median(rng.choice(v, (n, len(v))), axis=1)
    return np.median(v), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


__all__ = [k for k in dir() if not k.startswith("_") and k not in ("np", "pd", "smf", "st", "pdist", "squareform")]
