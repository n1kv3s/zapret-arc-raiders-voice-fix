Zapret ARC Raiders Voice Fix v0.1.0
Экспериментальное неофициальное дополнение для Flowseal Zapret 1.10.4.

Автор проверял только ALT11 EMBARK на своём компьютере под Windows:
голос ARC Raiders заработал, YouTube работает, Discord подключается.
Остальные 21 стратегия и голос THE FINALS не проверены.
Результат зависит от провайдера, маршрутизации, версии игры и стратегии.

Установка:
1. Нужна распакованная официальная сборка Zapret 1.10.4:
   https://github.com/Flowseal/zapret-discord-youtube/releases/tag/1.10.4
2. Запомните название текущей стратегии.
3. Скопируйте только 22 BAT-файла из этого ZIP в корень Zapret, рядом
   с service.bat. Сохраните оригинальные BAT и остальные файлы сборки.
4. Откройте service.bat от администратора.
5. Если служба уже есть: 2. Remove Services.
6. 1. Install Service -> general (ALT11 EMBARK).bat.
7. 3. Check Status. Проверьте голос в игре, YouTube и Discord.

Возврат: Remove Services -> Install Service -> прежний оригинальный BAT.
Во время смены службы обход временно прекращается.
Game Filter и IPSet автоматически не переключаются.
ALT5 сохранён с исходной пометкой NOT RECOMMENDED.

Добавлено ровно одно правило для TCP/443 и rtcp.on.epicgames.com:
multisplit, split-pos=1. Исходные параметры остальных профилей сохранены.
В ZIP нет winws.exe, WinDivert, DLL/SYS или новых загрузчиков.
Вызовы штатного service.bat сохранены. Антивирус отключать не требуется.
Автоматические проверки не заменяют запуск службы и тест голоса на Windows.

Проект: https://github.com/n1kv3s/zapret-arc-raiders-voice-fix
Обсуждение: https://github.com/Flowseal/zapret-discord-youtube/discussions/8129
Оригинальный движок: https://github.com/bol-van/zapret
Подготовлено с помощью ChatGPT (OpenAI). Это любительский проект,
без официального одобрения Flowseal, Embark или OpenAI.
Условия MIT и исходные уведомления приложены: LICENSE,
THIRD_PARTY_NOTICES.md и licenses/.
