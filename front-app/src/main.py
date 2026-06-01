from __future__ import annotations
import asyncio
import json
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pathlib import Path
import websockets

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "front-app.json"

def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def save_config(cfg):
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

def hmac_sha256(secret: str, message: str) -> str:
    import hmac, hashlib
    return hmac.new(secret.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).hexdigest()

def canonical_json(data: dict) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def sign_auth(secret: str, device_id: str, role: str, nonce: str, ts: int) -> str:
    return hmac_sha256(secret, f"{device_id}|{role}|{nonce}|{ts}")

def sign_command(secret: str, payload: dict) -> str:
    data = dict(payload)
    data.pop("signature", None)
    return hmac_sha256(secret, canonical_json(data))

def now_ts():
    return int(time.time())

class RelayClient:
    def __init__(self, cfg, inbox, outbox):
        self.cfg = cfg
        self.inbox = inbox
        self.outbox = outbox
        self.loop = None
        self.ws = None
        self.connected = False

    def start(self):
        th = threading.Thread(target=self._run_thread, daemon=True)
        th.start()

    def _run_thread(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self.run())

    async def run(self):
        while True:
            try:
                async with websockets.connect(self.cfg["relay_url"], ping_interval=20, ping_timeout=20) as ws:
                    self.ws = ws
                    self.connected = True
                    await ws.send(json.dumps({
                        "type": "hello",
                        "device_id": self.cfg["device_id"],
                        "role": self.cfg["role"],
                        "version": self.cfg.get("version", "1.0.0"),
                        "timestamp": now_ts(),
                    }))
                    challenge = json.loads(await ws.recv())
                    ts = now_ts()
                    await ws.send(json.dumps({
                        "type": "auth",
                        "device_id": self.cfg["device_id"],
                        "role": self.cfg["role"],
                        "timestamp": ts,
                        "signature": sign_auth(self.cfg["static_secret"], self.cfg["device_id"], self.cfg["role"], challenge["nonce"], ts),
                    }))
                    auth_ok = json.loads(await ws.recv())
                    self.inbox.put({"type": "log", "message": f"Connected: {auth_ok}"})

                    hb = asyncio.create_task(self.heartbeat())
                    sender = asyncio.create_task(self.sender())

                    try:
                        async for text in ws:
                            self.inbox.put(json.loads(text))
                    finally:
                        hb.cancel()
                        sender.cancel()
                        self.connected = False
            except Exception as e:
                self.connected = False
                self.inbox.put({"type": "log", "message": f"Relay error: {e}"})
                await asyncio.sleep(5)

    async def heartbeat(self):
        while True:
            await asyncio.sleep(15)
            if self.ws:
                await self.ws.send(json.dumps({"type":"heartbeat"}))

    async def sender(self):
        while True:
            payload = await asyncio.get_running_loop().run_in_executor(None, self.outbox.get)
            if self.ws:
                await self.ws.send(json.dumps(payload))

class SettingsDialog(tk.Toplevel):
    def __init__(self, master, cfg):
        super().__init__(master)
        self.title("Settings")
        self.cfg = dict(cfg)
        self.result = None

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        fields = [
            ("Relay URL", "relay_url"),
            ("Device ID", "device_id"),
            ("Static Secret", "static_secret"),
            ("Target local", "target_local"),
            ("Target pc", "target_pc"),
            ("Danger PIN", "dangerous_actions_pin"),
        ]
        self.vars = {}
        for i, (label, key) in enumerate(fields):
            ttk.Label(frm, text=label).grid(row=i, column=0, sticky="w", padx=4, pady=4)
            var = tk.StringVar(value=str(self.cfg.get(key, "")))
            self.vars[key] = var
            ttk.Entry(frm, textvariable=var, width=60, show="*" if "secret" in key or "pin" in key else "").grid(row=i, column=1, sticky="ew", padx=4, pady=4)

        frm.columnconfigure(1, weight=1)
        btns = ttk.Frame(frm)
        btns.grid(row=len(fields), column=0, columnspan=2, sticky="e")
        ttk.Button(btns, text="Save", command=self.on_save).pack(side="right", padx=4)
        ttk.Button(btns, text="Cancel", command=self.destroy).pack(side="right", padx=4)

    def on_save(self):
        for key, var in self.vars.items():
            self.cfg[key] = var.get()
        self.result = self.cfg
        self.destroy()

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Power Control")
        self.geometry("900x620")
        self.cfg = load_config()
        self.inbox = queue.Queue()
        self.outbox = queue.Queue()
        self.registry = {}

        self._build_ui()
        self.client = RelayClient(self.cfg, self.inbox, self.outbox)
        self.client.start()
        self.after(300, self.poll_inbox)

    def _build_ui(self):
        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        top = ttk.Frame(frm)
        top.pack(fill="x")
        ttk.Button(top, text="Settings", command=self.open_settings).pack(side="right", padx=4)

        status_box = ttk.LabelFrame(frm, text="Status", padding=10)
        status_box.pack(fill="x", pady=8)

        self.relay_label = ttk.Label(status_box, text="Relay: connecting...")
        self.relay_label.grid(row=0, column=0, sticky="w", padx=4, pady=2)
        self.local_label = ttk.Label(status_box, text="Local-node: unknown")
        self.local_label.grid(row=1, column=0, sticky="w", padx=4, pady=2)
        self.pc_label = ttk.Label(status_box, text="PC-agent: unknown")
        self.pc_label.grid(row=2, column=0, sticky="w", padx=4, pady=2)

        btn_box = ttk.LabelFrame(frm, text="Actions", padding=10)
        btn_box.pack(fill="x", pady=8)

        actions = [
            ("Wake", "wake"),
            ("Sleep", "sleep"),
            ("Shutdown", "shutdown"),
            ("Reboot", "reboot"),
            ("Beep test", "beep_test"),
            ("Refresh status", "refresh"),
        ]
        for idx, (title, action) in enumerate(actions):
            ttk.Button(btn_box, text=title, command=lambda a=action: self.on_action(a)).grid(row=0, column=idx, padx=4, pady=4)

        log_box = ttk.LabelFrame(frm, text="Log", padding=10)
        log_box.pack(fill="both", expand=True)

        self.log_text = tk.Text(log_box, height=20)
        self.log_text.pack(fill="both", expand=True)

    def open_settings(self):
        dlg = SettingsDialog(self, self.cfg)
        self.wait_window(dlg)
        if dlg.result:
            self.cfg = dlg.result
            save_config(self.cfg)
            self.log("Settings saved. Restart app to fully re-auth with new values.")

    def log(self, text: str):
        self.log_text.insert("end", text + "\n")
        self.log_text.see("end")

    def on_action(self, action: str):
        if action == "refresh":
            self.refresh_status()
            return
        self.send_action(action)

    def refresh_status(self):
        self.send_action("status", target=self.cfg["target_local"])
        self.send_action("status", target=self.cfg["target_pc"])

    def require_pin(self, action: str) -> bool:
        if not self.cfg.get("confirm_dangerous_actions", True):
            return True
        if action not in {"shutdown", "reboot"}:
            return True
        pin = simpledialog.askstring("Подтверждение", f"Введите PIN для {action}:", show="*")
        return pin == self.cfg.get("dangerous_actions_pin", "")

    def send_action(self, action: str, target: str | None = None):
        if not self.require_pin(action):
            messagebox.showerror("Ошибка", "Неверный PIN")
            return

        target = target or (self.cfg["target_local"] if action == "wake" else self.cfg["target_pc"])
        payload = {
            "type": "command",
            "request_id": f"req_{now_ts()}_{action}",
            "origin": self.cfg["device_id"],
            "target": target,
            "action": action,
            "issued_at": now_ts(),
            "expires_at": now_ts() + 30,
            "payload": {},
        }
        payload["signature"] = sign_command(self.cfg["static_secret"], payload)
        self.outbox.put(payload)
        self.log(f">>> {action} -> {target}")

    def poll_inbox(self):
        while True:
            try:
                msg = self.inbox.get_nowait()
            except queue.Empty:
                break

            typ = msg.get("type")
            if typ == "registry_status":
                nodes = msg.get("nodes", {})
                self.relay_label.config(text="Relay: online")
                self.local_label.config(text=f"Local-node: {'online' if self.cfg['target_local'] in nodes else 'offline'}")
                self.pc_label.config(text=f"PC-agent: {'online' if self.cfg['target_pc'] in nodes else 'offline'}")
            elif typ == "result":
                self.log(f"<<< RESULT {msg}")
            elif typ == "status":
                self.log(f"<<< STATUS {msg}")
            elif typ == "error":
                self.log(f"<<< ERROR {msg}")
            elif typ == "log":
                self.log(msg.get("message", ""))
            elif typ == "heartbeat_ack":
                pass
            else:
                self.log(f"<<< {msg}")

        if not self.client.connected:
            self.relay_label.config(text="Relay: offline")
        self.after(300, self.poll_inbox)

if __name__ == "__main__":
    App().mainloop()
