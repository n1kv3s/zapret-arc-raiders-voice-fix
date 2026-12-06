# Zapret ARC Raiders & THE FINALS Voice Fix — Flowseal 2.0.0

**[Скачать все 24 BAT одним ZIP](https://github.com/n1kv3s/zapret-arc-raiders-voice-fix/archive/refs/heads/flowseal-2.0.0.zip)**

BAT-файлы для голосового чата в ARC Raiders и THE FINALS на [Flowseal Zapret 2.0.0](https://github.com/Flowseal/zapret-discord-youtube/releases/tag/2.0.0).

Это мой личный проект. Я сделал его для себя с помощью Codex.

Лично я проверял только **ALT7 EMBARK**. У меня голосовой чат работает.

## Что добавлено

В каждый BAT я добавил одно правило для подключения к голосовому серверу Epic Games `rtcp.on.epicgames.com` по TCP на порту 443. Zapret использует `multisplit`, чтобы отправить первое сообщение TLS (`ClientHello`) несколькими TCP-сегментами. Остальные правила взяты из исходной стратегии Flowseal.

## Установка

Распакуй ZIP и закинь BAT-файлы в корневую папку Zapret 2.0.0, рядом с `service.bat`. Стратегии с пометкой **EMBARK** появятся в меню установки стратегии.

Комплект для [Flowseal 1.10.4](https://github.com/n1kv3s/zapret-arc-raiders-voice-fix/tree/main) доступен отдельно. [MIT License](LICENSE).
