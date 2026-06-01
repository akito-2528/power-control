from __future__ import annotations
import argparse
import os
import sys
from pathlib import Path

if sys.platform != "win32":
    raise SystemExit("windows_service.py supports Windows only")

import win32event
import win32service
import win32serviceutil
import servicemanager

SERVICE_NAME = "PowerControlPCAgent"
SERVICE_DISPLAY_NAME = "Power Control PC Agent"
SERVICE_DESCRIPTION = "WebSocket power control agent with PC speaker support."

class PCAgentService(win32serviceutil.ServiceFramework):
    _svc_name_ = SERVICE_NAME
    _svc_display_name_ = SERVICE_DISPLAY_NAME
    _svc_description_ = SERVICE_DESCRIPTION

    config_path = None

    def __init__(self, args):
        super().__init__(args)
        self.stop_event = win32event.CreateEvent(None, 0, 0, None)
        self.process = None

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        if self.process:
            try:
                self.process.terminate()
            except Exception:
                pass
        win32event.SetEvent(self.stop_event)

    def SvcDoRun(self):
        servicemanager.LogInfoMsg(f"{SERVICE_NAME} starting")
        python = sys.executable
        script = Path(__file__).resolve().parents[1] / "main.py"
        cfg = self.config_path or str(Path(__file__).resolve().parents[2] / "config" / "pc-agent.yaml")

        import subprocess
        self.process = subprocess.Popen(
            [python, "-m", "app.main", "--config", cfg],
            cwd=str(Path(__file__).resolve().parents[2]),
        )

        win32event.WaitForSingleObject(self.stop_event, win32event.INFINITE)
        servicemanager.LogInfoMsg(f"{SERVICE_NAME} stopped")

def _strip_config_arg():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--config")
    args, remaining = parser.parse_known_args()
    PCAgentService.config_path = args.config
    sys.argv = [sys.argv[0]] + remaining

def main():
    _strip_config_arg()
    win32serviceutil.HandleCommandLine(PCAgentService)

if __name__ == "__main__":
    main()
