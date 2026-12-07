#!/usr/bin/env python3
"""Проверка палитры по правилу «треть круга» (триада на художественном круге RYB).

Использование (в Windows `py -3` вместо `python3`):
  python3 color_triad.py "#C8102E" "#1F3A5F" ["#D9A441" ...]   — проверить цвета
  python3 color_triad.py --suggest "#F28C28"                    — подобрать пару к цвету

Ошибки: код возврата 2 при неверном цвете или аргументах.
Первые два цвета считаются главной парой: идеал 120° между ними на круге RYB
(тот самый круг «первичный / вторичный / третичный», где напротив красного зелёный).
Дальше скрипт подсказывает, каким текстом (белым или чёрным) писать поверх каждого
цвета по контрасту WCAG: пара цветов работает на внимание, текст должен читаться.
"""
import colorsys, re, sys

# Опорные точки: тон в RGB/HSV -> тон на круге RYB (Иттен). Между ними линейно.
RGB2RYB = [(0, 0), (30, 60), (60, 120), (120, 180), (240, 240), (280, 300), (360, 360)]
NAMES = [(0, "красный"), (30, "красно-оранжевый"), (60, "оранжевый"), (90, "жёлто-оранжевый"), (120, "жёлтый"),
         (150, "жёлто-зелёный"), (180, "зелёный"), (210, "сине-зелёный"), (240, "синий"), (270, "сине-фиолетовый"),
         (300, "фиолетовый"), (330, "красно-фиолетовый"), (360, "красный")]


def interp(x, table):
    for (x0, y0), (x1, y1) in zip(table, table[1:]):
        if x0 <= x <= x1:
            return y0 + (x - x0) * (y1 - y0) / (x1 - x0)
    return x


HEX_RE = re.compile(r"#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})")


class BadColor(ValueError):
    pass


def parse(h):
    m = HEX_RE.fullmatch(h.strip())
    if not m:
        raise BadColor(f"не цвет: «{h}». Нужен hex вида #RGB или #RRGGBB, например #C8102E")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def to_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02X}" for c in rgb)


def ryb_hue(rgb):
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    return interp(h * 360, RGB2RYB), s, v


def name(ryb):
    return min(NAMES, key=lambda p: abs(p[0] - ryb))[1]


def dist(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def lum(rgb):
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = map(f, rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def ryb_to_rgb_hue(ryb):
    return interp(ryb % 360, [(y, x) for x, y in RGB2RYB])


def suggest(hexcol):
    rgb = parse(hexcol)
    hue, s, v = ryb_hue(rgb)
    print(f"{hexcol}: {name(hue)} (RYB {hue:.0f}°)")
    if s < 0.18:
        print("  цвет нейтральный, пару по кругу не подобрать")
        return
    for sign in (+1, -1):
        target = (hue + sign * 120) % 360
        h = ryb_to_rgb_hue(target) / 360
        for vv, label in ((v, "та же яркость"), (max(0.25, v - 0.45), "темнее — для контраста")):
            c = colorsys.hsv_to_rgb(h, max(s, 0.55), vv)
            print(f"  {sign * 120:+d}° {name(target):18} {to_hex(c)}  ({label}, контраст {contrast(rgb, c):.1f}:1)")


def check(cols):
    data = [(c, parse(c)) for c in cols]
    print("Цвет       Тон RYB  Название            Насыщ.  Ярк.")
    for c, rgb in data:
        hue, s, v = ryb_hue(rgb)
        flag = "  (нейтральный, в круг не входит)" if s < 0.18 else ""
        print(f"{c:9}  {hue:6.0f}°  {name(hue):18}  {s:5.2f}  {v:5.2f}{flag}")
    chrom = [(c, rgb) for c, rgb in data if ryb_hue(rgb)[1] >= 0.18]
    if len(chrom) < 2:
        print("\nНужно минимум два насыщенных цвета для главной пары.")
        return
    (c1, a), (c2, b) = chrom[0], chrom[1]
    d = dist(ryb_hue(a)[0], ryb_hue(b)[0])
    verdict = "✅ треть круга" if 100 <= d <= 140 else ("⚠️ почти" if 85 <= d <= 155 else "❌ не триада")
    print(f"\nГлавная пара {c1} + {c2}: {d:.0f}° на круге RYB (идеал 120°) — {verdict}")
    print("Текст поверх каждого цвета (нужно от 4.5:1, для крупного заголовка от 3:1):")
    for c, rgb in chrom[:2]:
        w, k = contrast(rgb, (1, 1, 1)), contrast(rgb, (0, 0, 0))
        best = "белый" if w >= k else "чёрный"
        print(f"  {c}: белый {w:.1f}:1, чёрный {k:.1f}:1 → {best}" + ("" if max(w, k) >= 3 else "  ⚠️ ни один не читается"))
    for c, rgb in chrom[2:]:
        h = ryb_hue(rgb)[0]
        print(f"Акцент {c}: {dist(h, ryb_hue(a)[0]):.0f}° от {c1}, {dist(h, ryb_hue(b)[0]):.0f}° от {c2}")


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    args = sys.argv[1:]
    try:
        if not args or args[0] in ("-h", "--help"):
            print(__doc__)
            return 0
        if args[0] == "--suggest":
            if len(args) < 2:
                print("--suggest требует цвет: --suggest \"#F28C28\"", file=sys.stderr)
                return 2
            suggest(args[1])
        else:
            check(args)
    except BadColor as e:
        print(e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
