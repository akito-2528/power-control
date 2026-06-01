from __future__ import annotations
import asyncio
from ..settings import load_settings
from ..ws_client import PCAgentClient

def run_service_loop():
    cfg = load_settings()
    asyncio.run(PCAgentClient(cfg).run())
