from __future__ import annotations
import logging
from pathlib import Path
from .settings import settings

_audit_logger = logging.getLogger("relay.audit")
_audit_logger.setLevel(logging.INFO)

if not _audit_logger.handlers:
    path = Path(settings["logging"]["audit_file"])
    handler = logging.FileHandler(path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _audit_logger.addHandler(handler)

def audit(message: str) -> None:
    _audit_logger.info(message)
