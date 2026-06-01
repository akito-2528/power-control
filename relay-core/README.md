# relay-core

Публичный WebSocket relay.

## Запуск локально
```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Конфиг
- `config/relay.yaml`
- `config/allowed_devices.yaml`
