# Протокол

1. Клиент открывает WebSocket `/ws`
2. Шлёт hello:
```json
{"type":"hello","device_id":"front-main","role":"front","version":"1.0.0","timestamp":1710000000}
```
3. Сервер отвечает challenge:
```json
{"type":"challenge","nonce":"...","server_time":1710000001}
```
4. Клиент шлёт auth:
```json
{"type":"auth","device_id":"front-main","role":"front","timestamp":1710000002,"signature":"..."}
```
5. После `auth_ok` клиент может слать `command`, `status`, `heartbeat`.

Подпись auth:
`HMAC_SHA256(static_secret, "{device_id}|{role}|{nonce}|{timestamp}")`

Подпись command:
`HMAC_SHA256(static_secret, canonical_json(command_body_without_signature))`

Роли и ACL:
- front -> local: wake, status
- front -> pc: sleep, shutdown, reboot, beep_test, status
