# Zapret ARC Raiders & THE FINALS Voice Fix

**[Скачать все BAT одним ZIP](https://github.com/n1kv3s/zapret-arc-raiders-voice-fix/archive/refs/heads/main.zip)**

Неофициальное дополнение к [Flowseal Zapret 1.10.4](https://github.com/Flowseal/zapret-discord-youtube/releases/tag/1.10.4): 22 стратегии с суффиксом `EMBARK` для голосового чата ARC Raiders и THE FINALS.

**Совместимость: Flowseal Zapret 1.10.4.** В версии 2.0.0 другое ядро и формат BAT. Для неё нужен отдельный комплект.

## Какую стратегию выбрать

Начните с варианта `EMBARK` той стратегии, которая работает у вас на 1.10.4. Например, для `FAKE TLS AUTO ALT3` выберите `general (FAKE TLS AUTO ALT3 EMBARK).bat`. Проверьте голос в игре, поскольку результат зависит от сети и стратегии.

## Как установить

1. **[Скачайте ZIP](https://github.com/n1kv3s/zapret-arc-raiders-voice-fix/archive/refs/heads/main.zip)** и распакуйте. Перенесите все 22 `.bat` в папку существующего Zapret 1.10.4, рядом с `service.bat`. Оригинальные BAT сохраните.
2. Откройте `service.bat` от администратора. Если служба уже установлена, выберите **Remove Services**. Затем выберите **Install Service** и вариант `EMBARK` той стратегии, которая работает у вас.
3. Выберите **Check Status**, затем проверьте голос в игре.

**Возврат к оригиналу:** в `service.bat` выберите Remove Services → Install Service → прежний оригинальный BAT.

## Как это работает

В начало каждой стратегии добавлено отдельное правило для `rtcp.on.epicgames.com` на TCP-порту 443. Режим `multisplit` с `split-pos=1` разделяет данные соединения; это может помочь пройти фильтрацию DPI при подключении голосового сервиса. Все исходные правила Flowseal сохранены. Сам Zapret, `service.bat` и драйверы скачиваются в составе оригинальной сборки.

Основа: [Flowseal](https://github.com/Flowseal/zapret-discord-youtube) и [bol-van/zapret](https://github.com/bol-van/zapret).

Фикс подготовлен с помощью ChatGPT. [MIT License](LICENSE).
