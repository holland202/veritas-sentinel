"""End-to-end CLI checks (added 2026-12-12)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "repeated_ideation.json"


def _cli(*args: str, cwd: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONPATH=str(ROOT))
    return subprocess.run([sys.executable, "-m", "sentinel.cli", *args], cwd=cwd, env=env,
                          capture_output=True, text=True)


def test_analyze_requires_auth(tmp_path):
    result = _cli("analyze", str(FIXTURE), "--out", str(tmp_path), cwd=tmp_path)
    assert result.returncode != 0
    assert "--auth" in result.stderr


def test_analyze_seal_and_validate(tmp_path):
    key = tmp_path / "key"
    key.write_bytes(b"0123456789abcdef0123456789abcdef")
    result = _cli("analyze", str(FIXTURE), "--auth", "research-synthetic-v0.1", "--key-file", str(key),
                  "--out", str(tmp_path / "reports"), "--audit-log", str(tmp_path / "audit.jsonl"),
                  cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    package = next((tmp_path / "reports").glob("*.json"))
    assert _cli("validate", str(package), "--key-file", str(key), cwd=tmp_path).returncode == 0

    data = json.loads(package.read_text(encoding="utf-8"))
    data["progression_assessment"]["labeled_stage"] = "5_potential_imminence"
    package.write_text(json.dumps(data), encoding="utf-8")
    assert _cli("validate", str(package), cwd=tmp_path).returncode == 1
    assert _cli("validate", str(package), "--key-file", str(key), cwd=tmp_path).returncode == 1


def test_analyze_refuses_unregistered_auth(tmp_path):
    result = _cli("analyze", str(FIXTURE), "--auth", "yes", "--out", str(tmp_path),
                  "--audit-log", str(tmp_path / "audit.jsonl"), cwd=tmp_path)
    assert result.returncode == 1
    assert "AUTHORIZATION REFUSED" in result.stderr
