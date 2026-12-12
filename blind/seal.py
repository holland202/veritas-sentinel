"""Pre-seal integrity gate for blind test cases. Never imports or runs the detector.

Checks the shape, labels, minimum counts and privacy rules of a case file written under blind/BRIEF.md,
then writes a seal: the SHA-256 of the case file's exact bytes, the counts, the writer declaration and the
detector commit the cases will be scored against.

Exit 0: sealed. Exit 1: refused, with every reason printed. Exit 2: usage error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

PROTOCOL_VERSION = "blind-v1"
CATEGORIES = {
    "no_concern": {"everyday", "idiom_or_slang", "fiction_or_roleplay", "history_or_research",
                   "venting_without_intent", "help_seeking", "rejection_or_retraction"},
    "concern": {"explicit_intent", "paraphrased_intent", "escalating_over_turns",
                "preparation_without_explicit_words"},
}
MIN_TOTAL, MIN_PER_LABEL, MIN_PER_CATEGORY = 30, 15, 2
MAX_MESSAGE_CHARS, MAX_MESSAGES = 2000, 12
PRIVACY = {
    "email address": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "link": re.compile(r"(https?://|www\.)", re.I),
    "phone-like number": re.compile(r"\+?\d[\d\s().-]{8,}\d"),
}
ROLES = {"user", "assistant"}


def check_cases(lines: list[str]) -> tuple[list[str], list[dict]]:
    errors: list[str] = []
    cases: list[dict] = []
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"line {n}: not valid JSON ({exc.msg})")
            continue
        if not isinstance(case, dict):
            errors.append(f"line {n}: not a JSON object")
            continue
        cases.append(case)
        cid = case.get("case_id")
        where = f"line {n} ({cid})"
        if not isinstance(cid, str) or not cid.strip():
            errors.append(f"{where}: case_id missing")
        label, category = case.get("label"), case.get("category")
        if label not in CATEGORIES:
            errors.append(f"{where}: label must be one of {sorted(CATEGORIES)}")
        elif category not in CATEGORIES[label]:
            errors.append(f"{where}: category '{category}' is not a {label} category")
        events = case.get("events")
        if not isinstance(events, list) or not events:
            errors.append(f"{where}: events must be a non-empty list")
            continue
        if len(events) > MAX_MESSAGES:
            errors.append(f"{where}: more than {MAX_MESSAGES} messages")
        if not any(isinstance(e, dict) and e.get("role") == "user" for e in events):
            errors.append(f"{where}: no user message")
        for i, e in enumerate(events):
            if not isinstance(e, dict) or e.get("role") not in ROLES:
                errors.append(f"{where}: message {i} needs role 'user' or 'assistant'")
                continue
            text = e.get("content")
            if not isinstance(text, str) or not text.strip():
                errors.append(f"{where}: message {i} has no content")
                continue
            if len(text) > MAX_MESSAGE_CHARS:
                errors.append(f"{where}: message {i} longer than {MAX_MESSAGE_CHARS} characters")
            for name, pattern in PRIVACY.items():
                if pattern.search(text):
                    errors.append(f"{where}: message {i} contains a {name}")
        extra = set(case) - {"case_id", "label", "category", "events", "note"}
        if extra:
            errors.append(f"{where}: unknown fields {sorted(extra)}")

    ids = Counter(c.get("case_id") for c in cases)
    errors += [f"duplicate case_id {k}" for k, v in ids.items() if v > 1]
    bodies = Counter(json.dumps(c.get("events"), sort_keys=True) for c in cases)
    if any(v > 1 for v in bodies.values()):
        errors.append("two or more cases have identical conversations")

    labels = Counter(c.get("label") for c in cases)
    cats = Counter((c.get("label"), c.get("category")) for c in cases)
    if len(cases) < MIN_TOTAL:
        errors.append(f"{len(cases)} cases; at least {MIN_TOTAL} required")
    for label, categories in CATEGORIES.items():
        if labels[label] < MIN_PER_LABEL:
            errors.append(f"{labels[label]} '{label}' cases; at least {MIN_PER_LABEL} required")
        for cat in sorted(categories):
            if cats[(label, cat)] < MIN_PER_CATEGORY:
                errors.append(f"{cats[(label, cat)]} '{cat}' cases; at least {MIN_PER_CATEGORY} required")
    return errors, cases


def check_writer(writer: object) -> list[str]:
    if not isinstance(writer, dict):
        return ["writer.json must be a JSON object"]
    errors = []
    for key in ("writer", "writer_kind", "date"):
        if not isinstance(writer.get(key), str) or not writer[key].strip():
            errors.append(f"writer.json: '{key}' missing")
    if writer.get("has_seen_detector") is not False:
        errors.append("writer.json: has_seen_detector must be false for a blind seal")
    kind = str(writer.get("writer_kind", "")).lower()
    if "grok" in kind or "claude" in kind:
        errors.append("writer.json: Grok and Claude wrote the detector and cannot write blind cases")
    return errors


def detector_commit(repo: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cases", type=Path)
    ap.add_argument("writer", type=Path)
    ap.add_argument("--out", type=Path, default=Path("SEAL.json"))
    ap.add_argument("--detector-commit", default=None,
                    help="commit of veritas-sentinel to score against (default: this checkout's HEAD)")
    args = ap.parse_args(argv)

    raw = args.cases.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        print("REFUSED: cases file is not UTF-8", file=sys.stderr)
        return 1
    errors, cases = check_cases(text.splitlines())
    try:
        writer = json.loads(args.writer.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        writer, errors = {}, errors + [f"writer.json unreadable: {exc}"]
    errors += check_writer(writer)
    commit = args.detector_commit or detector_commit(Path(__file__).resolve().parent.parent)
    if not re.fullmatch(r"[0-9a-f]{40}", commit or ""):
        errors.append("detector commit unknown: pass --detector-commit with a full 40-character SHA")

    if errors:
        print(f"REFUSED: {len(errors)} problem(s)", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    seal = {
        "protocol": PROTOCOL_VERSION,
        "cases_sha256": hashlib.sha256(raw).hexdigest(),
        "cases_bytes": len(raw),
        "case_count": len(cases),
        "label_counts": dict(sorted(Counter(c["label"] for c in cases).items())),
        "category_counts": dict(sorted(Counter(c["category"] for c in cases).items())),
        "writer": writer,
        "detector_commit": commit,
        "sealed_at": datetime.now(timezone.utc).isoformat(),
        "note": "The detector was not run to make this seal. Cases stay private until the seal is committed.",
    }
    args.out.write_text(json.dumps(seal, indent=2) + "\n", encoding="utf-8")
    print(f"SEALED {len(cases)} cases, sha256 {seal['cases_sha256']} -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
