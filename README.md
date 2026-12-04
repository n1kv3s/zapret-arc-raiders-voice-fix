# Zapret ARC Raiders & THE FINALS Voice Fix

**[Скачать все BAT одним ZIP](https://github.com/n1kv3s/zapret-arc-raiders-voice-fix/archive/refs/heads/main.zip)**

Неофициальное дополнение к [Flowseal Zapret 1.10.4](https://github.com/Flowseal/zapret-discord-youtube/releases/tag/1.10.4): 22 стратегии с суффиксом `EMBARK` для голосового чата ARC Raiders и THE FINALS.

**Комплект рассчитан на 1.10.4.** Совместимость с Zapret 2.0.0 не проверялась.

## Что проверено

Я сделал фикс для себя с помощью ChatGPT. В октябре на **ALT11 EMBARK** у меня заработал голос в ARC Raiders. Тогда же я подтвердил, что THE FINALS работает.

**Обновление от 4 декабря 2026.** На Zapret 1.10.4 у меня перестал работать ALT11. Сейчас работает **FAKE TLS AUTO ALT3**. Если у вас тоже работает эта стратегия, из комплекта начните с `general (FAKE TLS AUTO ALT3 EMBARK).bat` и проверьте голос в игре. Вариант с `EMBARK` требует отдельной проверки. Результат зависит от сети и версии игры.

## Как установить

1. **[Скачайте ZIP](https://github.com/n1kv3s/zapret-arc-raiders-voice-fix/archive/refs/heads/main.zip)** и распакуйте. Перенесите все 22 `.bat` в папку существующего Zapret 1.10.4, рядом с `service.bat`. Оригинальные BAT сохраните.
2. Откройте `service.bat` от администратора. Если служба уже установлена, выберите **Remove Services**. Затем выберите **Install Service** и вариант `EMBARK` той стратегии, которая работает у вас.
3. Выберите **Check Status**, затем проверьте голос в игре.

**Возврат к оригиналу:** в `service.bat` выберите Remove Services → Install Service → прежний оригинальный BAT.

## Как это работает

В начало каждой стратегии добавлено отдельное правило для `rtcp.on.epicgames.com` на TCP-порту 443. Режим `multisplit` с `split-pos=1` разделяет данные соединения; это может помочь пройти фильтрацию DPI при подключении голосового сервиса. Все исходные правила Flowseal сохранены. Сам Zapret, `service.bat` и драйверы скачиваются в составе оригинальной сборки.

Основа: [Flowseal](https://github.com/Flowseal/zapret-discord-youtube) и [bol-van/zapret](https://github.com/bol-van/zapret).

[MIT License](LICENSE).
