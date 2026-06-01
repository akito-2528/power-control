from __future__ import annotations
from fastapi import WebSocket, WebSocketDisconnect
from shared.protocol import loads
from shared.crypto import verify_command
from shared.utils import now_ts
from .auth import issue_challenge, verify_auth, create_session, get_secret
from .registry import registry, ConnectionInfo
from .router import send_to_device, send_error, broadcast_status
from .acl import is_allowed
from .command_store import command_store
from .audit import audit
from .rate_limit import auth_limiter, command_limiter

async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    authed_device_id = None
    authed_role = None

    try:
        hello = loads(await websocket.receive_text())
        if hello.get("type") != "hello":
            await send_error(websocket, "expected hello", "bad_handshake")
            await websocket.close()
            return

        device_id = hello["device_id"]
        role = hello["role"]

        if not auth_limiter.allow(f"{device_id}:{role}"):
            await send_error(websocket, "too many auth attempts", "rate_limited")
            await websocket.close()
            return

        await websocket.send_json(issue_challenge(device_id))

        auth = loads(await websocket.receive_text())
        if auth.get("type") != "auth":
            await send_error(websocket, "expected auth", "bad_handshake")
            await websocket.close()
            return

        ok, reason = verify_auth(device_id, role, auth["timestamp"], auth["signature"])
        if not ok:
            audit(f"auth_failed device={device_id} role={role} reason={reason}")
            await send_error(websocket, f"auth failed: {reason}", "auth_failed")
            await websocket.close()
            return

        sess = create_session(device_id, role)
        registry.add(ConnectionInfo(device_id, role, websocket, sess.session_id, now_ts()))
        authed_device_id = device_id
        authed_role = role
        await websocket.send_json({"type": "auth_ok", "session_id": sess.session_id, "session_expires_at": sess.expires_at})
        audit(f"auth_ok device={device_id} role={role}")
        await broadcast_status()

        while True:
            msg = loads(await websocket.receive_text())
            msg_type = msg.get("type")

            if msg_type == "heartbeat":
                registry.update_seen(device_id)
                await websocket.send_json({"type": "heartbeat_ack", "at": now_ts()})
                continue

            if msg_type == "command":
                if not command_limiter.allow(device_id):
                    await send_error(websocket, "command rate limited", "rate_limited")
                    continue

                target = msg["target"]
                target_conn = registry.get(target)
                if not target_conn:
                    await send_error(websocket, f"target offline: {target}", "target_offline")
                    continue

                if not is_allowed(role, target_conn.role, msg["action"]):
                    await send_error(websocket, "acl denied", "acl_denied")
                    continue

                secret = get_secret(device_id, role)
                if not verify_command(secret, msg):
                    await send_error(websocket, "bad command signature", "bad_signature")
                    continue

                if msg["expires_at"] < now_ts():
                    await send_error(websocket, "command expired", "expired")
                    continue

                if command_store.seen(msg["request_id"]):
                    await send_error(websocket, "duplicate request_id", "duplicate")
                    continue

                command_store.mark_pending(msg["request_id"], device_id)
                audit(f"command origin={device_id} target={target} action={msg['action']} request={msg['request_id']}")
                await send_to_device(target, msg)
                continue

            if msg_type == "result":
                origin = command_store.pop_origin(msg["request_id"])
                if origin:
                    await send_to_device(origin, msg)
                    audit(f"result node={msg.get('node')} ok={msg.get('ok')} request={msg['request_id']}")
                continue

            if msg_type == "status":
                origin = msg.get("origin")
                if origin:
                    await send_to_device(origin, msg)
                continue

            await send_error(websocket, "unknown message type", "unknown_type")

    except WebSocketDisconnect:
        pass
    finally:
        if authed_device_id:
            registry.remove(authed_device_id)
            audit(f"disconnect device={authed_device_id} role={authed_role}")
            try:
                await broadcast_status()
            except Exception:
                pass
