"""Vercel serverless entrypoint for the Datum API.

Vercel bundles this file under ``api/`` and discovers the module-level ``app``
as the ASGI application. The ``backend`` and ``datum`` packages sit one level
up and are shipped via ``includeFiles`` in vercel.json, so the repo root has to
be on ``sys.path`` before they can be imported.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.main import app  # noqa: E402

__all__ = ["app"]
