# Zapret ARC Raiders Voice Fix

Небольшое неофициальное дополнение к [Flowseal Zapret 1.10.4](https://github.com/Flowseal/zapret-discord-youtube/releases/tag/1.10.4) для голосового чата **ARC Raiders**. В комплекте 22 копии исходных стратегий с суффиксом `EMBARK`: в каждую добавлено одно правило для `rtcp.on.epicgames.com`. Остальные команды сохранены.

## Как появился

Я сделал этот фикс для себя с помощью ChatGPT (OpenAI), взяв за основу ALT11. На моём компьютере под Windows голосовой чат ARC Raiders заработал, YouTube работает, Discord подключается. **Лично проверял только ALT11 EMBARK.** Остальные 21 стратегия сгенерирована по тому же принципу и требует проверки. Совместимость с **THE FINALS** предполагается, но не подтверждена.

Результат зависит от провайдера, маршрутизации, версии игры и стратегии. Автоматические проверки файлов не подтверждают работу голосового чата.

## Установка и возврат

1. Нужна распакованная сборка [Flowseal Zapret 1.10.4](https://github.com/Flowseal/zapret-discord-youtube/releases/tag/1.10.4) на Windows. Сохраните название текущей стратегии.
2. Скачайте `zapret-arc-raiders-voice-fix-v0.1.0.zip` из [Releases](https://github.com/n1kv3s/zapret-arc-raiders-voice-fix/releases). Скопируйте **только 22 BAT-файла** в корень Zapret, рядом с `service.bat`. Оригинальные стратегии оставьте на месте.
3. Откройте `service.bat` от администратора. Если служба уже установлена, выберите **2. Remove Services**, затем **1. Install Service → general (ALT11 EMBARK).bat**.
4. Выберите **3. Check Status**, затем проверьте голос в ARC Raiders, YouTube и Discord. Статус службы сам по себе не подтверждает работу голоса.

Для возврата: **Remove Services → Install Service → прежний оригинальный BAT**. При удалении службы обход временно прекращается. Game Filter и IPSet дополнение автоматически не переключает. ALT5 сохранён с исходным предупреждением автора `NOT RECOMMENDED`.

В ZIP нет `winws.exe`, WinDivert и новых загрузчиков. Существующие обращения BAT к `service.bat` сохранены; отключать антивирус для установки дополнения не требуется.

## Источники и авторство

Основа — [Flowseal/zapret-discord-youtube](https://github.com/Flowseal/zapret-discord-youtube), оригинальный движок — [bol-van/zapret](https://github.com/bol-van/zapret). Связанное обсуждение сообщества: [Flowseal #8129](https://github.com/Flowseal/zapret-discord-youtube/discussions/8129). Этот проект использует отдельное узкое правило; решение из обсуждения целиком не переносилось.

Модификации, инструменты и документация подготовлены с помощью ChatGPT (OpenAI); практическое тестирование выполнялось автором проекта. Это любительское дополнение, без официального одобрения Flowseal, Embark или OpenAI.

[MIT License](LICENSE) · [Оригинальные лицензионные уведомления](THIRD_PARTY_NOTICES.md) · [Проверки и сборка](docs/TESTING.md)
