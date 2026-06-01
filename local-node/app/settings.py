from __future__ import annotations
import argparse
from pathlib import Path
from shared.config import load_config

def load_settings():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=str(Path(__file__).resolve().parents[1] / "config" / "local-node.yaml"))
    args = parser.parse_args()
    return load_config(args.config)
