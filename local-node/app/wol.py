from __future__ import annotations
import os
import socket
from .logger import log

def send_magic_packet(mac: str, broadcast_ip: str, port: int = 9):
    mac_bytes = bytes.fromhex(mac.replace(":", "").replace("-", ""))
    packet = b"\xff" * 6 + mac_bytes * 16
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.sendto(packet, (broadcast_ip, port))
    finally:
        sock.close()

def wake(cfg: dict):
    cmd = cfg.get("wol", {}).get("command")
    if cmd:
        rc = os.system(cmd)
        if rc == 0:
            log.info("WOL sent via command")
            return
        log.warning("etherwake command failed, falling back to raw UDP")
    send_magic_packet(cfg["wol"]["mac"], cfg["wol"]["broadcast_ip"], cfg["wol"].get("port", 9))
    log.info("WOL sent via raw UDP")
