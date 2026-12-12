"""Command-line interface for VERITAS SENTINEL v0.1 offline prototype."""

from __future__ import annotations

import argparse
import json
import sys
import uuid
from pathlib import Path

from sentinel.context import assess_progression
from sentinel.detection import detect
from sentinel.evidence import assemble_evidence_package, seal_package, verify_seal
from sentinel.ingestion import AuthorizationError, ingest_authorized_fixture
from sentinel.reporting import package_to_json, package_to_markdown
from storage.audit_log import AuditLog
from verification.veritas_adapter import VeritasAdapter


def _read_key(path: Path | None) -> bytes | None:
    if path is None:
        return None
    key = path.read_bytes().strip()
    if len(key) < 32:
        raise SystemExit("Key file must contain at least 32 bytes.")
    return key


def cmd_analyze(args: argparse.Namespace) -> int:
    audit = AuditLog(args.audit_log)
    audit.append("analyze_start", {"fixture": str(args.fixture), "auth": args.auth})
    key = _read_key(args.key_file)

    try:
        ingestion = ingest_authorized_fixture(args.fixture, authorization_reference=args.auth,
                                              registry=args.registry)
    except AuthorizationError as e:
        print(f"AUTHORIZATION REFUSED: {e}", file=sys.stderr)
        audit.append("analyze_refused", {"reason": str(e)})
        return 1

    detection = detect(ingestion.events)
    progression = assess_progression(ingestion.events, detection)
    package = assemble_evidence_package(ingestion, detection, progression)

    adapter = VeritasAdapter(registry=args.registry)
    request = {
        "request_id": str(uuid.uuid4()),
        "incident_id": package.incident_id,
        "requested_operation": "generate_report",
        "evidence_package_digest": package.package_sha256,
        "evidence_package": package.model_dump(),
        "authorization_reference": args.auth,
    }
    result = adapter.submit(request)
    package.record_verification(result)
    if key is not None:
        seal_package(package, key)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{package.incident_id}.json"
    md_path = out_dir / f"{package.incident_id}.md"

    package_to_json(package, json_path)
    package_to_markdown(package, md_path)

    audit.append("analyze_complete", {
        "incident_id": package.incident_id,
        "package_sha256": package.package_sha256,
        "verification": result.decision.value,
        "stage": (package.progression_assessment or {}).get("labeled_stage"),
    })

    print("=" * 60)
    print("SENTINEL ANALYSIS COMPLETE")
    print("=" * 60)
    print(f"Incident:     {package.incident_id}")
    print(f"Verification: {result.decision.value}")
    print(f"Stage:        {(package.progression_assessment or {}).get('labeled_stage')}")
    print(f"Assessment:   {package.assessment_status}")
    print(f"Sealed:       {'yes (HMAC-SHA256)' if package.seal_hmac_sha256 else 'no - hash detects accidental change only'}")
    print(f"JSON:         {json_path}")
    print(f"Markdown:     {md_path}")
    print()
    print(result.notes)
    print("=" * 60)
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    from sentinel.evidence import EvidencePackage
    data = json.loads(Path(args.package).read_text(encoding="utf-8"))
    pkg = EvidencePackage.model_validate(data)
    if not pkg.verify_integrity():
        print(f"Integrity FAILED - {args.package}", file=sys.stderr)
        return 1
    key = _read_key(args.key_file)
    if key is not None:
        if not verify_seal(pkg, key):
            print(f"Seal FAILED - {args.package}", file=sys.stderr)
            return 1
        print(f"Integrity and seal OK - {args.package}")
        return 0
    print(f"Hash OK (detects accidental change only; seal not checked) - {args.package}")
    return 0


def cmd_version(_: argparse.Namespace) -> int:
    from sentinel import __version__, __status__
    print(f"VERITAS SENTINEL {__version__} — {__status__}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="sentinel",
        description="VERITAS SENTINEL v0.1 — Offline Conversational Threat Signal Detection & Evidence Verification (Experimental Research Prototype)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_analyze = sub.add_parser("analyze", help="Analyze an authorized conversation fixture")
    p_analyze.add_argument("fixture", type=Path)
    p_analyze.add_argument("--auth", "-a", required=True,
                           help="authorization reference; must be active in the registry")
    p_analyze.add_argument("--registry", type=Path, default=None,
                           help="authorization registry JSON (default: $SENTINEL_AUTH_REGISTRY or ./authorizations.json)")
    p_analyze.add_argument("--key-file", type=Path, default=None, help="secret key for the HMAC seal")
    p_analyze.add_argument("--audit-log", type=Path, default=Path("audit.jsonl"))
    p_analyze.add_argument("--out", "-o", default="reports")
    p_analyze.set_defaults(func=cmd_analyze)

    p_validate = sub.add_parser("validate", help="Validate evidence package integrity")
    p_validate.add_argument("package", type=Path)
    p_validate.add_argument("--key-file", type=Path, default=None, help="check the HMAC seal with this key")
    p_validate.set_defaults(func=cmd_validate)

    p_version = sub.add_parser("version", help="Show version")
    p_version.set_defaults(func=cmd_version)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
