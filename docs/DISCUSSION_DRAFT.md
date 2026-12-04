# Черновик комментария в Flowseal #8129

Не отправлен. Размещать после отдельного разрешения и открытия репозитория
с доступным релизом. Место:
https://github.com/Flowseal/zapret-discord-youtube/discussions/8129

---

Сделал для себя небольшой фикс голосового чата ARC Raiders на базе
Flowseal Zapret 1.10.4. В копии всех 22 стратегий добавил один первый профиль
TCP/443 для `rtcp.on.epicgames.com`: `multisplit`, `split-pos=1`.
Остальные параметры сохранены; списки, service.bat и бинарники не менял.
Game Filter/IPSet автоматически не включаются.

В октябре у меня заработал голос в ARC Raiders на ALT11 EMBARK. Тогда же
проверил THE FINALS. Сейчас на 1.10.4 у меня работает FAKE TLS AUTO ALT3,
а ALT11 перестал работать. Если у вас тоже работает FAKE TLS AUTO ALT3,
попробуйте его вариант с EMBARK и проверьте голос в игре.
Комплект рассчитан на 1.10.4. Совместимость с 2.0.0 пока не проверял.

Исходники: https://github.com/n1kv3s/zapret-arc-raiders-voice-fix
ZIP: https://github.com/n1kv3s/zapret-arc-raiders-voice-fix/archive/refs/heads/main.zip

Подготовлено с помощью ChatGPT. Это отдельное любительское дополнение,
не официальный фикс Flowseal.
