# История изменений

Формат: [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/), версии по [SemVer](https://semver.org/lang/ru/).

## [0.1.1] — 2026-12-07

### Исправлено
- Описания скиллов в кавычках: строгий YAML, `npx skills add` находит все три скилла.
- Проверка CI читает frontmatter строгим YAML.

## [0.1.0] — 2026-12-07

Первая версия.

### Добавлено
- `yandex-top3-seo`: чеклист аудита сайта на 41 пункт и справочник по топ-3 Яндекса, Google и ИИ-ответам.
- `zhivoy-tekst`: правила письма русского текста и скрипт проверки `proverka.py`, режим для сообщений в чат.
- `color-triad`: правило пары цветов на трети круга RYB и скрипт `color_triad.py`.
- Маркетплейс для Claude Code (`.claude-plugin/marketplace.json`), проверка в CI (`scripts/validate.py`).
