# local-node

Always-on агент для роутера/OpenWrt/Linux.

## Что умеет
- подключается к relay по WebSocket
- проходит HMAC auth
- принимает `wake` и `status`
- отправляет WOL через etherwake или raw UDP magic packet

## OpenWrt
Если Python на OpenWrt слишком тяжёлый, логика `wol.py` достаточно компактная, чтобы потом переписать её на shell/lua.
