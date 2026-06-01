from __future__ import annotations
import time
from pathlib import Path
from . import patterns
from ..logger import log
from .winring_loader import WinRing0Speaker

class Speaker:
    def __init__(self, enabled: bool = True, backend: str = "console"):
        self.enabled = enabled
        self.backend = backend
        self._winring = None

    def init(self):
        if not self.enabled:
            return
        if self.backend == "winring0":
            self._winring = WinRing0Speaker()
            self._winring.init(None)
            log.info("Direct WinRing0 device backend initialized")

    def close(self):
        if self._winring:
            try:
                self._winring.close()
            finally:
                self._winring = None

    def play(self, pattern):
        if not self.enabled:
            return

        for freq, duration in pattern:
            if self.backend == "winring0" and self._winring is not None:
                self._winring.play_tone(freq, duration)
                continue

            if freq <= 0:
                time.sleep(duration / 1000.0)
            else:
                log.info("BEEP freq=%s duration_ms=%s", freq, duration)
                time.sleep(duration / 1000.0)

    def startup(self):
        self.play(patterns.STARTUP)

    def suspend(self):
        self.play(patterns.SUSPEND)

    def shutdown(self):
        self.play(patterns.SHUTDOWN)

    def reboot(self):
        self.play(patterns.REBOOT)

    def test(self):
        self.play(patterns.TEST)
