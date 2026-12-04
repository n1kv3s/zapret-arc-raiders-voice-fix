# Настройки GitHub

- Имя: `zapret-arc-raiders-voice-fix`.
- Владелец: `n1kv3s`.
- Доступ на этапе подготовки: **Private**.
- Описание: `ARC Raiders & THE FINALS Voice Fix для Flowseal Zapret 1.10.4. Готовые BAT со стратегиями EMBARK.`
- Topics: `zapret`, `arc-raiders`, `voice-chat`, `embark`, `the-finals`,
  `windows`, `dpi`, `experimental`.
- Первый выпуск: `v0.1.0`, **Prerelease**, до публикации — **Draft**.
- Текст выпуска: `docs/RELEASE_v0.1.0.md`.
- Файлы: `dist/zapret-arc-raiders-voice-fix-v0.1.0.zip`, `dist/SHA256SUMS.txt`.

README ссылается на Flowseal. Обратная ссылка предусмотрена в черновике комментария к обсуждению #8129.
Закрытый проект не является GitHub-форком: публичный upstream не допускает
закрытого форка. Публичный комментарий и открытие репозитория — отдельный шаг
после разрешения владельца.

## Ветки и скачивание

- main: ровно 22 BAT, README.md и LICENSE. Это ветка по умолчанию.
- development: генератор, тесты, полные тексты лицензий и технические документы.
- Code → Download ZIP или первая ссылка в README скачивает компактный main.
- Готовый ZIP релиза имеет те же 24 файла, без папок.
- Пока репозиторий Private, скачивание доступно владельцу и приглашённым
  участникам. Черновик выпуска не является опубликованным релизом.

CI в development проверяет свои стратегии и реальные git-объекты main на
Linux и Windows. Для подготовки обновления main: закоммитьте проверенные
изменения в development, выполните `python3 scripts/prepare_main.py`, затем
`python3 scripts/check_distribution.py --ref main`. Команда prepare_main.py
создаёт только локальный коммит main; отправка выполняется отдельным git push.
Папки и сервисные файлы из development в main не переносятся.
