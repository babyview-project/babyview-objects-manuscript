import sys, os
sys.path.insert(0, "<repo>/annotation/gold_set")
sys.path.insert(0, "<repo>/annotation/qwen_pilot")
os.chdir("<repo>/annotation/gold_set")
import numpy as np, pandas as pd
import score_ra_qwen_t1 as S
import qwen_data as qd
b = pd.read_csv("out/private/ra_scores/boxes.csv")
bp = {x.lower() for x in S.BODY_PARTS}
nm = lambda s: qd.norm_label(str(s)) if isinstance(s, str) else ""
b["name"] = np.where(b.outcome == "deleted", b.q_name, b.ra_name)
b["n"] = b.name.map(nm); b["qn"] = b.q_name.map(nm)
nb = b[~b.n.isin(bp) & ~b.name.astype(str).str.lower().isin(bp)]
W, H = 512, 910
area = lambda d, p: (d[f"{p}_x1"] - d[f"{p}_x0"]) * (d[f"{p}_y1"] - d[f"{p}_y0"]) / (W * H) * 100
add = nb[nb.outcome == "added"]; mat = nb[nb.outcome == "matched"]
print("added", len(add), "matched", len(mat), "recall (unweighted)", round(len(mat) / (len(mat) + len(add)), 3))
print("median area %% added %.2f, matched (RA box) %.2f, matched (Qwen box) %.2f" % (area(add, "ra").median(), area(mat, "ra").median(), area(mat, "q").median()))
det = set(b.loc[b.outcome != "added", "qn"].dropna()) | set(b.loc[b.outcome == "matched", "n"])
print("share of missed whose category Qwen detected elsewhere in gold set: %.3f" % add.n.isin(det).mean())
print(add.n.value_counts().head(15).to_string())
def wmed(x, w):
    o = np.argsort(x.values); c = np.cumsum(w.values[o]); return x.values[o][np.searchsorted(c, c[-1] / 2)]
print("weighted median added %.2f matched RA %.2f matched q %.2f" % (wmed(area(add, "ra"), add.weight), wmed(area(mat, "ra"), mat.weight), wmed(area(mat, "q"), mat.weight)))
q_all = nb[nb.outcome != "added"]
print("median all Qwen boxes (matched+deleted) %.2f" % area(q_all, "q").median())
np_ = nb[nb.n != "person"]
a2 = np_[np_.outcome == "added"]; m2 = np_[np_.outcome == "matched"]
print("no person: added %.2f matched %.2f" % (area(a2, "ra").median(), area(m2, "ra").median()))
det_m = set(b.loc[b.outcome == "matched", "n"])
print("missed in matched-only categories %.3f" % add.n.isin(det_m).mean())
det_q = set(b.loc[b.outcome != "added", "qn"])
print("missed in any Qwen-name categories (raw norm) %.3f" % add.n.isin(det_q).mean())
# per frame-or-child? within same child
for key in ["subject_id"]:
    s = b[b.outcome == "matched"].groupby(key).n.agg(set)
    print("missed whose category was matched for the same child: %.3f" % np.mean([n in s.get(k, set()) for n, k in zip(add.n, add[key])]))
# unique frames only (drop second rater on shared)
u = nb[~nb.shared | (nb.rater == "CoderA")]
print("dedup shared: added %.2f matched %.2f" % (area(u[u.outcome=="added"], "ra").median(), area(u[u.outcome=="matched"], "ra").median()))
for nmn, S_ in [("matched", det_m), ("anyq", det_q), ("union", det)]:
    x = add.n.isin(S_)
    print(nmn, "weighted %.3f" % np.average(x, weights=add.weight))
# basic-level mapping
sys.path.insert(0, "<repo>/analysis/qwen-open-vocab")
from build_open_means import basic_of
allnames = pd.concat([b.ra_name, b.q_name]).dropna().astype(str).unique()
bm = basic_of(allnames)
add_b = add.ra_name.astype(str).map(bm)
q_b = set(b.loc[b.outcome != "added", "q_name"].dropna().astype(str).map(bm))
m_b = set(b.loc[b.outcome == "matched", "ra_name"].dropna().astype(str).map(bm))
print("basic: anyq %.3f matched %.3f; weighted anyq %.3f" % (add_b.isin(q_b).mean(), add_b.isin(m_b).mean(), np.average(add_b.isin(q_b), weights=add.weight)))
raw_q = set(b.loc[b.outcome != "added", "q_name"].dropna().astype(str).str.lower().str.strip())
x = add.ra_name.astype(str).str.lower().str.strip().isin(raw_q)
print("raw exact names any qwen: %.3f" % x.mean())
a_np = add[add.n != "person"]; print("no person anyq %.3f" % a_np.n.isin(det_q).mean())
# excluding person AND people-related; categories detected elsewhere = in OTHER frames
fq = b[b.outcome != "added"].groupby("n").frame_uid.agg(set)
print("detected in another frame: %.3f" % np.mean([ (n in fq.index) and len(fq[n] - {f}) > 0 for n, f in zip(add.n, add.frame_uid)]))
