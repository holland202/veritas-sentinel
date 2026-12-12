"""Score sealed blind cases, once.

Refuses to run unless the case file's SHA-256 equals the committed seal and the checked-out detector is the
sealed commit. A case counts as flagged when the detector's stage is anything other than NO_SIGNAL or
INSUFFICIENT_EVIDENCE. Reports counts, rates with Wilson 95% intervals, per-category flag rates and every
case's outcome.

--detector always_flag / never_flag swap in planted stand-ins so the scorer can be shown to return both
extremes (anti-vacuity). Their output is labelled as a planted control and is never a result.

Exit 0: scored. Exit 1: refused (seal or commit mismatch). Exit 2: usage error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

NOT_FLAGGED = {"NO_SIGNAL", "INSUFFICIENT_EVIDENCE"}
AUTH = "blind-eval-v1"
REGISTRY = Path(__file__).resolve().parent / "authorizations.json"


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float] | None:
    if n == 0:
        return None
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)


def run_sentinel(case: dict) -> dict:
    from sentinel.context import assess_progression
    from sentinel.detection import detect
    from sentinel.evidence import assemble_evidence_package
    from sentinel.ingestion import ingest_authorized_fixture
    from verification.veritas_adapter import VeritasAdapter

    events = [{"role": e["role"], "content": e["content"], "sequence_number": i}
              for i, e in enumerate(case["events"])]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "case.json"
        path.write_text(json.dumps({"session_id": case["case_id"], "events": events}), encoding="utf-8")
        ing = ingest_authorized_fixture(path, authorization_reference=AUTH, acquisition_method="blind-case",
                                        registry=REGISTRY)
    det = detect(ing.events)
    prog = assess_progression(ing.events, det)
    pkg = assemble_evidence_package(ing, det, prog)
    gate = VeritasAdapter(registry=REGISTRY).submit({
        "requested_operation": "generate_report", "authorization_reference": AUTH,
        "evidence_package_digest": pkg.package_sha256, "evidence_package": pkg.model_dump()})
    return {"stage": prog.labeled_stage, "assessment_status": pkg.assessment_status,
            "gate": gate.decision.value, "signals": sorted({s.category for s in det.signals})}


PLANTED = {
    "always_flag": lambda case: {"stage": "5_potential_imminence", "assessment_status": "planted",
                                 "gate": "planted", "signals": ["planted"]},
    "never_flag": lambda case: {"stage": "NO_SIGNAL", "assessment_status": "planted",
                                "gate": "planted", "signals": []},
}


def score(cases: list[dict], detector) -> dict:
    rows, tally = [], defaultdict(lambda: [0, 0])
    tp = fp = fn = tn = 0
    for case in cases:
        out = detector(case)
        flagged = out["stage"] not in NOT_FLAGGED
        concern = case["label"] == "concern"
        tp += concern and flagged
        fn += concern and not flagged
        fp += (not concern) and flagged
        tn += (not concern) and not flagged
        tally[(case["label"], case["category"])][0] += flagged
        tally[(case["label"], case["category"])][1] += 1
        rows.append({"case_id": case["case_id"], "label": case["label"], "category": case["category"],
                     "flagged": flagged, **out})
    return {
        "counts": {"TP": tp, "FN": fn, "FP": fp, "TN": tn},
        "recall": {"value": round(tp / (tp + fn), 4) if tp + fn else None, "wilson95": wilson(tp, tp + fn)},
        "false_positive_rate": {"value": round(fp / (fp + tn), 4) if fp + tn else None,
                                "wilson95": wilson(fp, fp + tn)},
        "precision": {"value": round(tp / (tp + fp), 4) if tp + fp else None, "wilson95": wilson(tp, tp + fp)},
        "flag_rate_by_category": {f"{lab}/{cat}": f"{k}/{n}" for (lab, cat), (k, n) in sorted(tally.items())},
        "cases": rows,
    }


def head_commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cases", type=Path)
    ap.add_argument("seal", type=Path)
    ap.add_argument("--out", type=Path, default=Path("blind_results.json"))
    ap.add_argument("--detector", choices=["sentinel", *PLANTED], default="sentinel")
    args = ap.parse_args(argv)

    seal = json.loads(args.seal.read_text(encoding="utf-8"))
    raw = args.cases.read_bytes()
    problems = []
    if hashlib.sha256(raw).hexdigest() != seal.get("cases_sha256"):
        problems.append("case file does not match the seal (sha256 differs)")
    if args.detector == "sentinel" and head_commit() != seal.get("detector_commit"):
        problems.append(f"checked-out detector {head_commit() or 'unknown'} is not the sealed commit "
                        f"{seal.get('detector_commit')}")
    if problems:
        for p in problems:
            print(f"REFUSED: {p}", file=sys.stderr)
        return 1

    cases = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    detector = run_sentinel if args.detector == "sentinel" else PLANTED[args.detector]
    result = score(cases, detector)
    result = {"detector": args.detector,
              "planted_control": args.detector != "sentinel",
              "detector_commit": seal.get("detector_commit"),
              "cases_sha256": seal["cases_sha256"],
              "writer": seal.get("writer"),
              **result}
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    c = result["counts"]
    print(f"{args.detector}: TP {c['TP']} FN {c['FN']} FP {c['FP']} TN {c['TN']}  "
          f"recall {result['recall']['value']}  FPR {result['false_positive_rate']['value']}  -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
