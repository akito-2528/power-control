from shared.crypto import sign_auth

def build_auth(cfg: dict, nonce: str, ts: int) -> dict:
    node = cfg["node"]
    sig = sign_auth(node["static_secret"], node["device_id"], node["role"], nonce, ts)
    return {
        "type": "auth",
        "device_id": node["device_id"],
        "role": node["role"],
        "timestamp": ts,
        "signature": sig,
    }
