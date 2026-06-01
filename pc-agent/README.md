# pc-agent

Windows-агент управления питанием и железной пищалкой.

## Режимы запуска
1. Интерактивный:
```bat
python -m app.main --config .\config\pc-agent.yaml
```

2. Как сервис:
```bat
python -m app.service.windows_service --config .\config\pc-agent.yaml install
python -m app.service.windows_service start
```

## PC speaker
Поддерживаются два backend:
- `console` — безопасный fallback, просто логирует сигналы
- `winring0` — реальный PC speaker через WinRing0

### Требования для `winring0`
- Administrator
- Наличие реального System Speaker
- Файлы `WinRing0x64.dll` и `WinRing0x64.sys` в `pc-agent/bin`
- Windows Defender/политики безопасности могут блокировать драйвер

## Команды
- sleep
- shutdown
- reboot
- beep_test
- status
