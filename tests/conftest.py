"""Point every test at the synthetic authorization registry."""
from __future__ import annotations

import os
from pathlib import Path

os.environ["SENTINEL_AUTH_REGISTRY"] = str(Path(__file__).parent / "fixtures" / "authorizations.json")
