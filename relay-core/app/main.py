from __future__ import annotations
from fastapi import FastAPI, WebSocket
from .ws_server import websocket_endpoint

app = FastAPI(title="power-control-relay")

@app.get("/health")
async def health():
    return {"ok": True}

@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await websocket_endpoint(websocket)
