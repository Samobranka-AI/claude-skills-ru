#!/usr/bin/env python3
"""
Проверка русского текста на следы ИИ-генерации.

    python3 proverka.py файл.md [файл2.md ...]
    cat текст.txt | python3 proverka.py
    python3 proverka.py --chat ответ.txt   # сообщение в чат: Kwork, Telegram, WhatsApp
    python3 proverka.py --strict файл.md   # код возврата 1, если вес замечаний 5 и выше

Показывает не счётчик, а конкретные места с контекстом — чтобы сразу править.
Ничего не меняет в файлах. В Windows запускайте через `py -3`.

Коды возврата: 0 — готово (или есть замечания без --strict); 1 — с --strict вес 5 и выше;
2 — файл не найден, не читается, не в UTF-8, либо неизвестный флаг.
"""

HELP = __doc__

import sys
import re
import os

# Маркеры сгруппированы по типу. Вес: 2 — почти всегда машина, 1 — сигнал в сочетании.
MARKERS = [
    (2, 'конструкция «не только… но и»', [
        r'не только\b.{0,60}?\bно и', r'это не просто\b', r'больше чем просто',
        r'не столько\b.{0,40}?\bсколько',
    ]),
    (2, 'канцелярское «является»', [
        r'\bявляет(ся|ются)\b', r'представля(ет|ют) собой', r'выступа(ет|ют) в качестве',
    ]),
    (2, 'слова-пустышки', [
        r'\bбезусловно\b', r'крайне важно', r'\bкроме того\b', r'\bболее того\b',
        r'таким образом', r'следует отметить', r'важно отметить', r'стоит отметить',
        r'стоит подчеркнуть', r'важно подчеркнуть', r'\bв целом\b', r'\bпо сути\b',
        r'в контексте', r'вместе с тем', r'важно понимать', r'в современном мире',
    ]),
    (2, 'мораль в конце', [
        r'помните,\s*что', r'главное\s*[—-]\s*это', r'подводя итог', r'в заключение',
        r'надеемся, что',
    ]),
    (1, 'рекламные эпитеты', [
        r'\bуникальн', r'\bинновацион', r'\bэффективн', r'\bгармони', r'\bидеальн',
        r'\bмощн', r'\bпередов', r'революцион',
    ]),
    (2, 'безымянные авторитеты', [
        r'эксперты счита', r'психологи счита', r'специалисты отмеча',
        r'исследования показыва', r'учёные установи', r'по мнению специалистов',
    ]),
    (1, 'канцелярит', [
        r'осуществля', r'\bданн(ый|ая|ое|ые)\b', r'\bв целях\b', r'посредством',
        r'\bв рамках\b', r'\bввиду\b', r'вышеуказанн',
    ]),
    (1, 'причастный довесок', [
        r'подчёркивая', r'обеспечивая', r'отражая,', r'способствуя', r'демонстрируя',
    ]),
]


# Режим --chat: признаки «письма» и «отчёта» там, где человек пишет в мессенджер.
# Источники: humanizer-ru (ilyautov, паттерны 5, 19, 21, 22, 37), ru-text (talkstream, §F).
CHAT_MARKERS = [
    (2, 'фразы чат-бота', [
        r'отличный вопрос', r'\bконечно!', r'рад помочь', r'с удовольствием',
        r'надеюсь,? (это|мой ответ)', r'если (у вас )?(будут|возникнут) вопросы',
        r'обращайтесь', r'буду рад(а)? (помочь|сотрудничеству|ответить)',
        r'давайте разберёмся', r'давайте рассмотрим',
    ]),
    (2, 'пересказ вопроса вместо ответа', [
        r'^\s*(вы )?(спрашиваете|интересуетесь)', r'^\s*отвечаю на ваш вопрос',
        r'^\s*по вашему вопросу',
    ]),
    (1, 'вступление к списку с двоеточием', [
        r'^[^\n]{0,60}(следующ|изменил бы|предлагаю|что (будет|сделаю|получите))[^\n]*:\s*$',
    ]),
    (2, 'пункт-ярлык «Слово. пояснение» или «Слово: пояснение»', [
        r'^\s*(\d+[.)]|[-•–—])?\s*[А-ЯЁ][а-яё]+(\s[а-яё]+){0,2}[.:]\s+[А-ЯЁ]',
    ]),
]


def scan_chat(body: str) -> list:
    """Проверки формы сообщения. Возвращает список (вес, ярлык, деталь)."""
    notes = []
    n = len(body.strip())
    if n > 900:
        notes.append((3, 'длина', f'{n} знаков: это письмо, а не сообщение. '
                      'Норма до 600–700, иначе разбить на два сообщения'))
    elif n > 700:
        notes.append((1, 'длина', f'{n} знаков: на грани, проверьте, что можно выкинуть'))
    items = re.findall(r'^\s*(\d+[.)]|[-•])\s+', body, re.M)
    if len(items) > 5:
        notes.append((2, 'список', f'{len(items)} пунктов: в чате хватит 2–4, остальное голосом или файлом'))
    if re.search(r'^\s*\d+[.)]\s', body, re.M):
        notes.append((1, 'нумерация', 'в чате пишут «- » или просто строки, нумерация читается как отчёт'))
    for ch, what in (('—', 'длинное тире'), ('–', 'короткое тире')):
        k = body.count(ch)
        if k:
            notes.append((1, 'типографика', f'{what} ×{k}: с телефона ставят дефис или запятую'))
    if '«' in body:
        notes.append((1, 'типографика', '«ёлочки»: в чате прямые "кавычки" или без кавычек'))
    if re.search(r'\*\*|^#{1,4}\s', body, re.M):
        notes.append((2, 'разметка', 'жирный или заголовки: мессенджер покажет звёздочки и решётки'))
    paras = [p for p in re.split(r'\n\s*\n', body.strip()) if p.strip()]
    if len(paras) > 4:
        notes.append((1, 'абзацы', f'{len(paras)} абзацев: для одного сообщения много'))
    last = paras[-1] if paras else ''
    if paras and not re.search(r'\?|пришлите|скиньте|напишите|созвон|давайте|жду|когда (будет|сможете)', last, re.I):
        notes.append((1, 'концовка', 'нет следующего шага или вопроса: чем кончается переписка?'))
    return notes


def scan(text: str, name: str, chat: bool = False):
    """Возвращает (число замечаний, вес)."""
    body = text
    # фронтматтер не проверяем — это служебные поля
    if body.startswith('---'):
        parts = body.split('---', 2)
        if len(parts) == 3:
            body = parts[2]

    found = []
    for weight, label, patterns in MARKERS:
        for p in patterns:
            for m in re.finditer(p, body, re.I):
                s, e = max(0, m.start() - 50), min(len(body), m.end() + 50)
                ctx = re.sub(r'\s+', ' ', body[s:e]).strip()
                found.append((weight, label, m.group(0), ctx))

    notes = []
    if chat:
        for weight, label, patterns in CHAT_MARKERS:
            for p in patterns:
                for m in re.finditer(p, body, re.I | re.M):
                    s, e = max(0, m.start() - 30), min(len(body), m.end() + 50)
                    ctx = re.sub(r'\s+', ' ', body[s:e]).strip()
                    found.append((weight, label, m.group(0).strip(), ctx))
        notes = scan_chat(body)

    dashes = body.count('—')
    paragraphs = max(1, body.count('\n\n'))
    # в чате тире считает scan_chat, тут не дублируем
    dash_rate = 0 if chat else dashes / paragraphs

    mode = '  [режим чата]' if chat else ''
    print(f"\n{'='*70}\n{name}  —  {len(body)} знаков{mode}")
    if not found and not notes and dash_rate <= 0.6:
        print("  чисто")
        return 0, 0

    by_label = {}
    for w, label, hit, ctx in found:
        by_label.setdefault(label, []).append((hit, ctx))

    for label, items in sorted(by_label.items(), key=lambda x: -len(x[1])):
        print(f"\n  ▸ {label}: {len(items)}")
        for hit, ctx in items[:4]:
            print(f"      «{hit}»  …{ctx}…")
        if len(items) > 4:
            print(f"      … и ещё {len(items) - 4}")

    if dash_rate > 0.6:
        print(f"\n  ▸ длинных тире: {dashes} на {paragraphs} абзацев "
              f"({dash_rate:.1f} на абзац — многовато, норма до 0.6)")

    if notes:
        print("\n  ▸ форма сообщения:")
        for _, label, detail in notes:
            print(f"      {label}: {detail}")

    score = sum(w for w, _, _, _ in found) + sum(w for w, _, _ in notes)
    verdict = ("переписать" if score >= 12 else
               "поправить точечно" if score >= 5 else "почти чисто")
    print(f"\n  итог: {len(found) + len(notes)} замечаний, вес {score} → {verdict}")
    return len(found) + len(notes), score


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8', errors='replace')
        except (AttributeError, ValueError):
            pass
    argv = sys.argv[1:]
    if '--help' in argv or '-h' in argv:
        print(HELP)
        return 0
    known = {'--chat', '--strict'}
    unknown = [a for a in argv if a.startswith('-') and a not in known]
    if unknown:
        print(f"неизвестный флаг: {' '.join(unknown)}\n", file=sys.stderr)
        print(HELP, file=sys.stderr)
        return 2
    chat = '--chat' in argv
    strict = '--strict' in argv
    args = [a for a in argv if not a.startswith('-')]
    worst = 0
    if not args:
        if sys.stdin.isatty():
            print("Текст не передан. Укажите файл или подайте текст на вход:\n", file=sys.stderr)
            print(HELP, file=sys.stderr)
            return 2
        data = sys.stdin.buffer.read().decode('utf-8', 'replace')
        _, score = scan(data, 'текст со входа', chat)
        worst = score
    else:
        total = 0
        for path in args:
            try:
                with open(path, encoding='utf-8-sig') as f:
                    text = f.read()
            except FileNotFoundError:
                print(f"нет файла: {path}", file=sys.stderr)
                return 2
            except UnicodeDecodeError:
                print(f"файл не в кодировке UTF-8: {path}", file=sys.stderr)
                return 2
            except OSError as e:
                print(f"не удалось прочитать {path}: {e.strerror}", file=sys.stderr)
                return 2
            count, score = scan(text, os.path.basename(path), chat)
            total += count
            worst = max(worst, score)
        print(f"\n{'='*70}\nвсего совпадений по всем файлам: {total}")
    return 1 if strict and worst >= 5 else 0


if __name__ == '__main__':
    sys.exit(main())
