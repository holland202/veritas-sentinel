"""
Encryption-at-rest design notes and minimal placeholder (v0.1).

Full production key management is OUT OF SCOPE for this experimental prototype.
Current behavior: writes plaintext JSON and records a warning.
Do not treat stored packages as protected against local inspection.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
import json


class EncryptedStore:
    def __init__(self, root: Path | str = "store"):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def put(self, incident_id: str, package: dict[str, Any]) -> Path:
        path = self.root / f"{incident_id}.json"
        payload = {
            "_store_warning": (
                "v0.1 research placeholder — content is NOT encrypted at rest. "
                "Do not store real sensitive data here."
            ),
            "package": package,
        }
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        return path

    def get(self, incident_id: str) -> dict[str, Any] | None:
        path = self.root / f"{incident_id}.json"
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return data.get("package")
