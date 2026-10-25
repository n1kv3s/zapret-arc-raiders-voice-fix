# Zapret ARC Raiders & THE FINALS Voice Fix

**[Скачать все BAT одним ZIP](https://github.com/n1kv3s/zapret-arc-raiders-voice-fix/archive/refs/heads/main.zip)**

Неофициальное дополнение к [Flowseal Zapret 1.10.4](https://github.com/Flowseal/zapret-discord-youtube/releases/tag/1.10.4): 22 стратегии с суффиксом `EMBARK` для голосового чата ARC Raiders и THE FINALS.

## Что проверено

Я сделал фикс для себя с помощью ChatGPT (OpenAI). На **ALT11 EMBARK** у меня заработал голос ARC Raiders; YouTube работает, Discord подключается. **THE FINALS тоже работает** — подтверждено мной 25 октября 2026 года. Из комплекта лично проверял только ALT11; остальные 21 стратегия требуют отдельных тестов. Результат зависит от сети и версии игры.

## Как установить

1. **[Скачайте ZIP](https://github.com/n1kv3s/zapret-arc-raiders-voice-fix/archive/refs/heads/main.zip)** и распакуйте. Перенесите все 22 `.bat` в папку существующего Zapret 1.10.4, рядом с `service.bat`. Оригинальные BAT сохраните.
2. Откройте `service.bat` от администратора. Если служба уже установлена: **Remove Services → Install Service → general (ALT11 EMBARK).bat**.
3. Выберите **Check Status**, затем проверьте голос в игре.

**Возврат:** Remove Services → Install Service → прежний оригинальный BAT. При смене службы обход временно прекращается. Game Filter и IPSet автоматически не переключаются. ALT5 оставлен с исходным предупреждением `NOT RECOMMENDED`.

## Как это работает

В начало каждой стратегии добавлено отдельное правило для `rtcp.on.epicgames.com` на TCP-порту 443. Режим `multisplit` с `split-pos=1` разделяет данные соединения; это может помочь пройти фильтрацию DPI при подключении голосового сервиса. Все исходные правила Flowseal сохранены. Сам Zapret, `service.bat` и драйверы скачиваются в составе оригинальной сборки.

Основа: [Flowseal](https://github.com/Flowseal/zapret-discord-youtube) и [bol-van/zapret](https://github.com/bol-van/zapret). Обсуждение сообщества: [Flowseal #8129](https://github.com/Flowseal/zapret-discord-youtube/discussions/8129).

[MIT License](LICENSE). Генератор, тесты и подробные документы находятся в ветке [development](https://github.com/n1kv3s/zapret-arc-raiders-voice-fix/tree/development). Автоматические проверки файлов не заменяют игровой тест.
