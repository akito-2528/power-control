# Deployment

## 1. Relay на Railway

### Переменные
- `RELAY_CONFIG_PATH=/app/config/relay.yaml`
- `RELAY_ALLOWED_DEVICES_PATH=/app/config/allowed_devices.yaml`

### Команда запуска
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Файлы
- `relay-core/config/relay.yaml`
- `relay-core/config/allowed_devices.yaml`

### Railway
1. Создать новый Python service
2. Залить папку `relay-core`
3. Прописать env
4. Получить URL вида `https://your-relay.up.railway.app`
5. Во всех конфигах клиентов заменить `ws://` на `wss://`

---

## 2. local-node на OpenWrt/Linux

### Пакеты
```bash
python3 -m pip install -r requirements.txt
```

### Если есть `etherwake`
Проверь:
```bash
which etherwake
```

### Запуск
```bash
python -m app.main --config ./config/local-node.yaml
```

### Автозапуск
Сделай systemd unit или init-скрипт OpenWrt.

---

## 3. pc-agent на Windows

### Установка зависимостей
```bat
pip install -r requirements.txt
```

### Интерактивный запуск
```bat
python -m app.main --config .\config\pc-agent.yaml
```

### Установка как сервис
```bat
python -m app.service.windows_service --config .\config\pc-agent.yaml install
python -m app.service.windows_service start
```

### Важно
В папке `pc-agent/bin` должны лежать:
- `WinRing0x64.dll`
- `WinRing0x64.sys`

---

## 4. front-app

### Запуск
```bash
python src/main.py
```

### Первичная настройка
- вписать `relay_url`
- заменить `static_secret`
- проверить `target_local` и `target_pc`
- при необходимости сменить PIN
