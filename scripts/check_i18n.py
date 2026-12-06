#!/usr/bin/env python3
"""Check the greeting translations in i18n/ (plan 0011).

The conformance suite checks that every stack follows these files; this script checks the files themselves.
It doesn't know what any greeting should say, only the rules every correct file follows (SPEC.md 4.1):

- one file per supported language, as listed in SPEC.md 4.1, and no others;
- valid UTF-8 JSON with exactly the expected keys, and no duplicate keys;
- every greeting with a name contains {name} exactly once; greetings without a name contain no placeholder;
- text is NFC-normalized, has no surrounding whitespace and no control or format characters
  (U+202F, the French narrow no-break space, is a space separator, not a format character);
- punctuation follows each language's typography: Spanish opens "!" and "?" with "¡" and "¿", French puts a
  narrow no-break space (U+202F) before "!", "?", ":" and ";", other languages put no space there.

Standard library only. Usage: python3 scripts/check_i18n.py [repo-root]
Exits 0 when every file passes, 1 otherwise, listing every problem found.
"""
import json
import pathlib
import re
import sys
import unicodedata

SCHEMA_VERSION = 1
TIMES_OF_DAY = ["morning", "afternoon", "evening", "night"]
TOP_KEYS = {"$schemaVersion", "greeting", "greetingAnonymous"}
NARROW_NBSP = " "


def supported_languages(spec):
    """The language codes listed on SPEC.md's "Supported languages" line, so the list lives in one place."""
    for line in spec.read_text(encoding="utf-8").splitlines():
        if line.startswith("- **Supported languages:**"):
            return re.findall(r"`([a-z]{2})`", line.split(".")[0])
    return []


def no_duplicate_keys(pairs):
    keys = [k for k, _ in pairs]
    dupes = sorted({k for k in keys if keys.count(k) > 1})
    if dupes:
        raise ValueError("duplicate keys: " + ", ".join(dupes))
    return dict(pairs)


def check_text(lang, where, text, named):
    problems = []
    if not isinstance(text, str) or not text:
        return [f"{where}: must be a non-empty string"]
    if text != text.strip():
        problems.append(f"{where}: has leading or trailing whitespace")
    if text != unicodedata.normalize("NFC", text):
        problems.append(f"{where}: is not NFC-normalized")
    bad = sorted({f"U+{ord(c):04X}" for c in text if unicodedata.category(c) in ("Cc", "Cf")})
    if bad:
        problems.append(f"{where}: contains control or format characters: {', '.join(bad)}")
    placeholders = re.findall(r"\{[^}]*\}", text)
    if named and placeholders != ["{name}"]:
        problems.append(f"{where}: must contain {{name}} exactly once, found {placeholders or 'none'}")
    if not named and ("{" in text or "}" in text):
        problems.append(f"{where}: a greeting without a name must not contain a placeholder")
    for i, ch in enumerate(text):
        if ch not in "!?:;":
            continue
        before = text[i - 1] if i else ""
        if lang == "fr":
            if before != NARROW_NBSP:
                problems.append(f"{where}: French needs U+202F (narrow no-break space) before '{ch}'")
        elif before.isspace():
            problems.append(f"{where}: no space before '{ch}'")
    if lang == "es":
        for close, open_ in (("!", "¡"), ("?", "¿")):
            if text.count(close) != text.count(open_):
                problems.append(f"{where}: Spanish opens every '{close}' with '{open_}'")
    return problems


def check_file(lang, path):
    try:
        data = json.loads(path.read_bytes().decode("utf-8"), object_pairs_hook=no_duplicate_keys)
    except (UnicodeDecodeError, ValueError) as e:
        return [f"{path.name}: not valid UTF-8 JSON: {e}"]
    if not isinstance(data, dict):
        return [f"{path.name}: must be a JSON object"]
    problems = []
    if set(data) != TOP_KEYS:
        missing, extra = TOP_KEYS - set(data), set(data) - TOP_KEYS
        if missing:
            problems.append(f"{path.name}: missing keys: {', '.join(sorted(missing))}")
        if extra:
            problems.append(f"{path.name}: unknown keys: {', '.join(sorted(extra))}")
    version = data.get("$schemaVersion")
    if "$schemaVersion" in data and (type(version) is not int or version != SCHEMA_VERSION):
        problems.append(f"{path.name}: $schemaVersion must be {SCHEMA_VERSION}")
    for section, named in (("greeting", True), ("greetingAnonymous", False)):
        if section not in data:
            continue
        templates = data[section]
        if not isinstance(templates, dict):
            problems.append(f"{path.name}: {section} must be an object")
            continue
        missing = [t for t in TIMES_OF_DAY if t not in templates]
        extra = [t for t in templates if t not in TIMES_OF_DAY]
        if missing:
            problems.append(f"{path.name}: {section} is missing: {', '.join(missing)}")
        if extra:
            problems.append(f"{path.name}: {section} has unknown keys: {', '.join(extra)}")
        if not missing and not extra and list(templates) != TIMES_OF_DAY:
            problems.append(f"{path.name}: {section} keys must be in the order {', '.join(TIMES_OF_DAY)}")
        for tod in TIMES_OF_DAY:
            if tod in templates:
                problems += check_text(lang, f"{path.name} {section}.{tod}", templates[tod], named)
    return problems


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
    langs = supported_languages(root / "SPEC.md")
    if not langs:
        print("SPEC.md: couldn't find the 'Supported languages' line in section 4.1")
        return 1
    present = {p.stem for p in (root / "i18n").glob("*.json")}
    problems = [f"i18n/{lang}.json: missing (listed in SPEC.md 4.1)" for lang in langs if lang not in present]
    problems += [f"i18n/{lang}.json: not a supported language in SPEC.md 4.1" for lang in sorted(present - set(langs))]
    for lang in langs:
        if lang in present:
            problems += check_file(lang, root / "i18n" / f"{lang}.json")
    for p in problems:
        print(p)
    print(f"{len(langs)} languages checked, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
