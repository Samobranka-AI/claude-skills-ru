#!/usr/bin/env python3
"""Проверка репозитория: frontmatter у скиллов, валидность JSON, поиск секретов и личных путей.

Запуск из корня репозитория: python3 scripts/validate.py [--release]
Флаг --release дополнительно требует, чтобы в репозитории не осталось плейсхолдера владельца (его заменяют перед публикацией).
Код возврата 0 — всё в порядке, 1 — есть ошибки.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SECRET_RES = [
    (re.compile("s" + "k-[A-Za-z0-9_\\-]{20,}"), "ключ API в стиле OpenAI"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"), "токен GitHub"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "ключ AWS"),
    (re.compile(r"xox[abprs]-[A-Za-z0-9-]{10,}"), "токен Slack"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "приватный ключ"),
    (re.compile(r"(?i)(api[_-]?key|secret|password|passwd)\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"), "похоже на пароль или ключ"),
    (re.compile("/Us" + "ers/[A-Za-z0-9._-]+/"), "абсолютный путь пользователя macOS"),
    (re.compile(r"/home/[A-Za-z0-9._-]+/"), "абсолютный путь пользователя Linux"),
    (re.compile(r"[A-Za-z0-9._%+-]+@(gmail|yandex|mail|outlook)\.[a-z]{2,}"), "личная почта"),
]
SKIP_DIRS = {".git"}
errors = []


def err(msg):
    errors.append(msg)


def read(path):
    """Читает файл как UTF-8 и приводит переводы строк к \\n."""
    return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")


def unquote(value):
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_frontmatter(text):
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    fm = {}
    key = None
    for line in text[4:end].split("\n"):
        if not line.strip():
            continue
        if line[0] not in " \t":
            m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
            if not m:
                return None
            key = m.group(1)
            fm[key] = unquote(m.group(2).strip())
            if key == "description" and fm[key][:1] in (">", "|"):
                err("description: блочные скаляры > и | не поддерживаются, пишите описание одной строкой")
                fm[key] = ""
    return fm


def check_strict_yaml(path, text):
    """Строгий YAML: так frontmatter читают npx skills, claude.ai и другие агенты."""
    try:
        import yaml
    except ImportError:
        print("  (PyYAML не установлен, строгая проверка YAML пропущена: pip install pyyaml)")
        return
    parts = text.replace("\r\n", "\n").split("---", 2)
    if len(parts) < 3:
        return
    try:
        yaml.safe_load(parts[1])
    except yaml.YAMLError as e:
        first = str(e).splitlines()[0]
        err(f"{path.relative_to(ROOT)}: frontmatter не читается как YAML ({first}); "
            "значение с «: » возьмите в кавычки")


def check_skills():
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    if not skills:
        err("в skills/ нет ни одного SKILL.md")
    for path in skills:
        folder = path.parent.name
        text = read(path)
        check_strict_yaml(path, text)
        fm = parse_frontmatter(text)
        if fm is None:
            err(f"{path.relative_to(ROOT)}: нет корректного frontmatter")
            continue
        for k in fm:
            if k not in ALLOWED:
                err(f"{path.relative_to(ROOT)}: нестандартное поле «{k}»")
        name = fm.get("name", "")
        if name != folder:
            err(f"{path.relative_to(ROOT)}: name «{name}» не совпадает с папкой «{folder}»")
        if not NAME_RE.match(name) or len(name) > 64:
            err(f"{path.relative_to(ROOT)}: недопустимое имя «{name}»")
        desc = fm.get("description", "")
        if not desc:
            if not any("блочные скаляры" in e for e in errors):
                err(f"{path.relative_to(ROOT)}: пустой description")
        elif len(desc) > 1024:
            err(f"{path.relative_to(ROOT)}: description {len(desc)} знаков, максимум 1024")
        if text.count("\n") > 500:
            err(f"{path.relative_to(ROOT)}: больше 500 строк, вынесите часть в references/")


def check_json():
    broken_marketplace = False
    files = list(ROOT.rglob("*.json"))
    for path in files:
        if any(p in SKIP_DIRS for p in path.parts):
            continue
        try:
            json.loads(read(path))
        except Exception as e:
            err(f"{path.relative_to(ROOT)}: невалидный JSON ({e})")
            if path.name == "marketplace.json":
                broken_marketplace = True
    mp = ROOT / ".claude-plugin" / "marketplace.json"
    if not mp.exists():
        err(".claude-plugin/marketplace.json не найден")
        return
    if broken_marketplace:
        return
    data = json.loads(read(mp))
    for key in ("name", "owner", "plugins"):
        if key not in data:
            err(f"marketplace.json: нет поля «{key}»")
    for plug in data.get("plugins", []):
        for s in plug.get("skills", []):
            if not (ROOT / s / "SKILL.md").exists():
                err(f"marketplace.json: плагин «{plug.get('name')}» ссылается на отсутствующий {s}")


def check_secrets():
    this = Path(__file__).resolve()
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(p in SKIP_DIRS for p in path.parts) or path.resolve() == this:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for rx, label in SECRET_RES:
            m = rx.search(text)
            if m:
                err(f"{path.relative_to(ROOT)}: {label}")


def check_release():
    this = Path(__file__).resolve()
    placeholder = re.compile("OW" + "NER|TRIBUTE_LINK|OFERTA_LINK|@БОТ")
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(p in SKIP_DIRS for p in path.parts) or path.resolve() == this:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        m = placeholder.search(text)
        if m:
            err(f"{path.relative_to(ROOT)}: остался плейсхолдер {m.group(0)}")


def main():
    check_skills()
    check_json()
    check_secrets()
    if "--release" in sys.argv[1:]:
        check_release()
    if errors:
        print("Найдены ошибки:")
        for e in errors:
            print(" -", e)
        return 1
    print("Проверка пройдена: frontmatter, JSON, секреты.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
