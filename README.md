# Power Control - Full MVP+

Удалённое управление домашним ПК через WebSocket relay на Railway без VPN и без входящих соединений в локалку.

## Компоненты
- `relay-core` — публичный брокер WebSocket
- `local-node` — always-on агент на OpenWrt/Linux, отправляет WOL
- `pc-agent` — Windows-агент: sleep/shutdown/reboot/status/beep test + PC speaker
- `front-app` — desktop-приложение управления на Tkinter

## Твоя сеть
- Router: `192.168.2.1`
- PC IP: `192.168.2.130`
- PC MAC: `C8:60:00:CA:C3:04`

## Безопасность
- HMAC challenge-response
- HMAC подпись команд
- ACL по ролям
- anti-replay
- pairing через ручное добавление устройства в `allowed_devices.yaml`
- WSS в проде
- PIN в UI на опасные команды

## Статус проекта
Это расширенный MVP, близкий к продукту:
- рабочий relay
- рабочий local-node
- рабочий front-app
- рабочий pc-agent для интерактивного запуска
- Windows service wrapper и WinRing0 backend включены как практическая реализация, но требуют теста на реальной Win10/Win11 машине с наличием PC speaker и доступным WinRing0
