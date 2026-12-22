"""Check data/ against data/MANIFEST.json (size and SHA-256 of every file):  python -m bvobjects.manifest"""
import hashlib
import json
import sys

from .data import DATA


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def verify():
    man = json.loads((DATA / "MANIFEST.json").read_text())
    bad = []
    for rel, m in man.items():
        p = DATA / rel
        if not p.exists():
            bad.append(f"missing: {rel}")
        elif p.stat().st_size != m["bytes"] or sha256(p) != m["sha256"]:
            head = p.read_bytes()[:200]
            bad.append(f"changed: {rel}" + (" (a Git LFS pointer: run 'git lfs pull')" if b"git-lfs" in head else ""))
    print(f"data/: {len(man)} files checked against MANIFEST.json; {len(bad)} problems")
    for b in bad:
        print("  " + b)
    return not bad


if __name__ == "__main__":
    sys.exit(0 if verify() else 1)
