from __future__ import annotations
import asyncio
from .settings import load_settings
from .ws_client import PCAgentClient

def main():
    cfg = load_settings()
    asyncio.run(PCAgentClient(cfg).run())

if __name__ == "__main__":
    main()
