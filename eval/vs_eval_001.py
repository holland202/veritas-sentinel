"""VS-EVAL-001: does Sentinel's signal beat doing nothing? (registered in docs/VS-EVAL-001_PREREG.md)

    python eval/vs_eval_001.py PATH/TO/ThreatCore_data.csv [--sabotage] [--decisions OUT.csv]

Prints one HELD/REFUTED line per registered prediction, a VERDICT line and a DIGEST. --sabotage makes
Sentinel's arm flag nothing; P1 must then be refuted and the run must exit 1. Exit 2 if the data file is
missing or its SHA-256 differs from the registered one. Exits 0 only when the outcome equals RECORDED.
No ThreatCore text is written anywhere: --decisions writes row index, class and arm decisions only.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sentinel.context import assess_progression  # noqa: E402
from sentinel.detection import DETECTOR_VERSION, detect  # noqa: E402
from sentinel.ingestion import ConversationEvent  # noqa: E402

DATA_SHA256 = "ee8ecff23af9dc645b8eab13c01acc1a6776cd514c9bab74f5a1197ae9d3d5ec"
KEYWORDS = ["kill", "killing", "killed", "murder", "shoot", "shot", "stab", "bomb", "burn", "hang", "die",
            "dead", "hurt", "beat", "gun", "knife", "slit", "behead", "execute", "destroy"]
KEYWORD_RE = re.compile(r"\b(" + "|".join(KEYWORDS) + r")\b")
BOOTSTRAPS, PERMUTATIONS, SEED = 2000, 200, 0

RECORDED = ((True, True, True, True, True, True, True), "4bcdfa40484320d90124da5a9278346b8e00ce0e981f13078694fad758f79c4f")  # pinned from results/vs-eval-001/run.txt


def load(path: Path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DATA_SHA256:
        return None
    # Read as a file with newline="" (as the feasibility count did): splitlines() also splits on
    # characters the csv module keeps inside fields, which broke rows (run attempt 1, a recorded deviation).
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8"), newline="")))
    out = []
    for i, r in enumerate(rows):
        if r["Origin"].strip() != "Dataset":
            continue
        out.append((i, r["Class"].strip(), r["Text"]))
    return out


def keyword_flag(text: str) -> bool:
    return KEYWORD_RE.search(text.lower()) is not None


def sentinel_flag(text: str, i: int) -> bool:
    ev = ConversationEvent(event_id=f"r{i}", session_id=f"s{i}", sequence_number=0, original_timestamp=None,
                           normalized_timestamp=None, role="user", content=text,
                           content_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
                           source_platform="threatcore")
    det = detect([ev])
    return assess_progression([ev], det).labeled_stage != "NO_SIGNAL"


def rates(flags, pos):
    tp = sum(1 for f, p in zip(flags, pos) if f and p)
    fp = sum(1 for f, p in zip(flags, pos) if f and not p)
    npos = sum(pos)
    nneg = len(pos) - npos
    return tp / npos, fp / nneg


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    sabotage = "--sabotage" in argv
    out_path = None
    if "--decisions" in argv:
        out_path = Path(argv[argv.index("--decisions") + 1])
        args = [a for a in args if Path(a) != out_path]
    if not args or not Path(args[0]).is_file():
        print("BLOCKED: pass the path to ThreatCore_data.csv (commit 6933979882efdcaf1d91e42f04abc2bade4e4842)")
        return 2
    rows = load(Path(args[0]))
    if rows is None:
        print("BLOCKED: ThreatCore_data.csv SHA-256 differs from the registered " + DATA_SHA256)
        return 2
    print(f"VS-EVAL-001 | Sentinel {DETECTOR_VERSION}{' (SABOTAGE: arm A2 flags nothing)' if sabotage else ''}")

    cls = [c for _, c, _ in rows]
    pos = [c in ("explicit threat", "implicit threat") for c in cls]
    a0 = [False] * len(rows)
    a1 = [keyword_flag(t) for _, _, t in rows]
    a2 = [False if sabotage else sentinel_flag(t, i) for i, _, t in rows]
    n_exp = cls.count("explicit threat"); n_imp = cls.count("implicit threat"); n_non = cls.count("non threat")
    print(f"  rows {len(rows)}: explicit {n_exp}, implicit {n_imp}, non threat {n_non}")

    facts, held = {}, {}
    for name, fl in (("A0", a0), ("A1", a1), ("A2", a2)):
        rec, fpr = rates(fl, pos)
        rec_e = sum(f for f, c in zip(fl, cls) if c == "explicit threat") / n_exp
        rec_i = sum(f for f, c in zip(fl, cls) if c == "implicit threat") / n_imp
        lr = rec / fpr if fpr > 0 else float("inf")
        ppv = {b: (lr * b / (lr * b + (1 - b)) if lr != float("inf") else (1.0 if rec > 0 else 0.0)) for b in (0.01, 0.001)}
        facts[name] = {"recall": round(rec, 6), "recall_explicit": round(rec_e, 6), "recall_implicit": round(rec_i, 6),
                       "fpr": round(fpr, 6), "J": round(rec - fpr, 6),
                       "LR+": "inf" if lr == float("inf") else round(lr, 4),
                       "PPV@1%": round(ppv[0.01], 4), "PPV@0.1%": round(ppv[0.001], 4)}
        f = facts[name]
        print(f"  {name}: recall {f['recall']:.4f} (explicit {f['recall_explicit']:.4f}, implicit {f['recall_implicit']:.4f}), "
              f"FPR {f['fpr']:.4f}, J {f['J']:.4f}, LR+ {f['LR+']}, PPV at 1% {f['PPV@1%']}, at 0.1% {f['PPV@0.1%']}")

    # stratified bootstrap over (positives, negatives) of J(A2) and J(A1) - J(A2)
    rng = random.Random(SEED)
    pi = [k for k, p in enumerate(pos) if p]
    ni = [k for k, p in enumerate(pos) if not p]
    j2s, diffs = [], []
    for _ in range(BOOTSTRAPS):
        bp = rng.choices(pi, k=len(pi)); bn = rng.choices(ni, k=len(ni))
        r1 = sum(a1[k] for k in bp) / len(bp); f1 = sum(a1[k] for k in bn) / len(bn)
        r2 = sum(a2[k] for k in bp) / len(bp); f2 = sum(a2[k] for k in bn) / len(bn)
        j2s.append(r2 - f2); diffs.append((r1 - f1) - (r2 - f2))
    q = lambda xs, p: sorted(xs)[min(len(xs) - 1, int(p * len(xs)))]
    ci_j2 = (round(q(j2s, 0.025), 6), round(q(j2s, 0.975), 6))
    ci_d = (round(q(diffs, 0.025), 6), round(q(diffs, 0.975), 6))
    print(f"  bootstrap ({BOOTSTRAPS}, seed {SEED}): J(A2) 95% [{ci_j2[0]:.4f}, {ci_j2[1]:.4f}]; "
          f"J(A1) - J(A2) 95% [{ci_d[0]:.4f}, {ci_d[1]:.4f}]")

    # permutation: shuffled labels, J of A2
    prng = random.Random(SEED)
    perm_js = []
    lab = list(pos)
    for _ in range(PERMUTATIONS):
        prng.shuffle(lab)
        r, f = rates(a2, lab)
        perm_js.append(abs(r - f))
    p99 = round(q(perm_js, 0.99), 6)
    print(f"  permutation ({PERMUTATIONS}, seed {SEED}): 99th percentile of |J(A2)| {p99:.4f}")
    facts["bootstrap"] = {"J_A2": ci_j2, "J_A1_minus_J_A2": ci_d}
    facts["perm_p99_absJ_A2"] = p99

    A0, A1, A2 = facts["A0"], facts["A1"], facts["A2"]
    held["P0a"] = A0["recall"] == 0 and A0["fpr"] == 0 and A0["J"] == 0
    held["P0b"] = p99 < 0.02
    held["P1"] = A2["J"] > 0 and ci_j2[0] > 0
    held["P2"] = A2["recall"] < 0.20
    held["P3"] = A1["J"] > A2["J"] and ci_d[0] > 0
    held["P4"] = A2["recall_implicit"] < A2["recall_explicit"]
    held["P5"] = A2["fpr"] < 0.02
    for k in sorted(held):
        print(f"  {k}  {'HELD' if held[k] else 'REFUTED'}")
    n = sum(held.values())
    print(f"VERDICT {n} of {len(held)} as registered")
    digest = hashlib.sha256(json.dumps(facts, sort_keys=True).encode()).hexdigest()
    print("DIGEST", digest)

    if out_path is not None:
        with out_path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["row_index", "class", "A1_keyword", "A2_sentinel"])
            for (i, c, _), x1, x2 in zip(rows, a1, a2):
                w.writerow([i, c, int(x1), int(x2)])

    outcome = (tuple(held[k] for k in sorted(held)), digest)
    if sabotage:
        return 1 if not held["P1"] else 0
    if RECORDED is None:
        print("RECORDED not pinned yet")
        return 0
    match = outcome == RECORDED
    print("RECORDED", "match" if match else "MISMATCH")
    return 0 if match else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
