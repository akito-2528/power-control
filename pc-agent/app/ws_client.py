from __future__ import annotations
import asyncio
import websockets
from shared.protocol import dumps, loads
from shared.utils import now_ts
from .auth import build_auth
from .command_handler import handle_command
from .speaker.core import Speaker, patterns
from .logger import log

class PCAgentClient:
    def __init__(self, cfg: dict):
        speaker_cfg = cfg.get("speaker", {})
        self.cfg = cfg
        self.speaker = Speaker(
            enabled=speaker_cfg.get("enabled", True),
            backend=speaker_cfg.get("backend", "console"),
        )

    async def run(self):
        relay = self.cfg["relay"]
        node = self.cfg["node"]

        while True:
            try:
                self.speaker.init()
                self.speaker.startup()
                async with websockets.connect(
    relay["url"],
    ping_interval=20,
    ping_timeout=20,
    proxy=None,
) as ws:
                    await ws.send(dumps({
                        "type": "hello",
                        "device_id": node["device_id"],
                        "role": node["role"],
                        "version": node.get("version", "1.0.0"),
                        "timestamp": now_ts(),
                    }))
                    challenge = loads(await ws.recv())
                    auth = build_auth(self.cfg, challenge["nonce"], now_ts())
                    await ws.send(dumps(auth))
                    auth_ok = loads(await ws.recv())
                    if auth_ok.get("type") != "auth_ok":
                        raise RuntimeError(f"bad auth response: {auth_ok}")

                    if self.cfg.get("speaker", {}).get("startup_beep", True):
                        self.speaker.startup()

                    log.info("connected to relay")
                    hb_task = asyncio.create_task(self.heartbeat(ws))

                    try:
                        async for text in ws:
                            msg = loads(text)
                            if msg.get("type") == "command":
                                result = await handle_command(self.cfg, msg, self.speaker)
                                await ws.send(dumps(result))
                            elif msg.get("type") == "registry_status":
                                log.info("registry update: %s", msg.get("nodes"))
                            elif msg.get("type") == "error":
                                log.error("relay error: %s", msg)
                    finally:
                        hb_task.cancel()

            except Exception as e:
                log.exception("relay connection failed: %s", e)
                await asyncio.sleep(relay.get("reconnect_delay_sec", 5))
            finally:
                self.speaker.close()

    async def heartbeat(self, ws):
        interval = self.cfg["relay"].get("heartbeat_interval_sec", 15)
        while True:
            await asyncio.sleep(interval)
            await ws.send(dumps({"type": "heartbeat"}))
