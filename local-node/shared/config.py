from __future__ import annotations
from pathlib import Path
from typing import Any, Dict
import json
import yaml

def load_config(path: str | Path) -> Dict[str, Any]:
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    if p.suffix.lower() in {".yaml", ".yml"}:
        return yaml.safe_load(text)
    if p.suffix.lower() == ".json":
        return json.loads(text)
    raise ValueError(f"Unsupported config format: {p.suffix}")
