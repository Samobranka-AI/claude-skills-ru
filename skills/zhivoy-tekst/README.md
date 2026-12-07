# zhivoy-tekst

Скилл для письма русского текста без следов ИИ-генерации. Основной файл: [SKILL.md](SKILL.md). Проверка: `python3 scripts/proverka.py файл.md`, для сообщений в чат `--chat`.

## Авторство и лицензии

Скилл основан на открытых проектах, оба под лицензией MIT:

- [humanizer-ru](https://github.com/ilyautov/humanizer-ru), Copyright (c) 2026 Ilya Utov. Оттуда взяты паттерны машинного русского текста и часть правил режима чата (паттерны 5, 19, 21, 22, 37).
- [blader/humanizer](https://github.com/blader/humanizer), Copyright (c) 2025 Siqi Chen. Исходный английский набор признаков ИИ-текста, на котором построен humanizer-ru.
- [talkstream/ru-text](https://github.com/talkstream/ru-text), Copyright (c) 2026 Arseniy Kamyshev (MIT). Шкала регистров и деловой этикет в мессенджерах для режима чата.

Логика «газетной заметки», двенадцать запретов, список того, что сохранять, и скрипт `scripts/proverka.py` написаны для этого репозитория на основе перечисленных идей. Уведомление: [NOTICE.md](../../NOTICE.md) в корне репозитория. Полные тексты лицензий: [LICENSE-THIRD-PARTY](LICENSE-THIRD-PARTY).
