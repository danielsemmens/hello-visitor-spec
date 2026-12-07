#!/usr/bin/env python3
"""Check the word filter's lists in moderation/ (plan 0012).

- sources.json pins one external list per supported language (SPEC.md 4.1) to a commit and a SHA-256 checksum,
  with its licence and credit;
- extra.txt and allow.txt hold entries in normalized form (SPEC.md section 2), one per line, without duplicates;
- extra.txt contains blockedtestword, which the conformance suite uses; allow.txt never does, and every
  allow.txt entry gives a reason;
- with --download, each pinned file is downloaded and must match its checksum: the same check every stack makes
  at build time. Nothing is printed from the downloaded lists.

Standard library only. Usage: python3 scripts/check_moderation.py [--download] [repo-root]
Exits 0 when everything passes, 1 otherwise, listing every problem found.
"""
import hashlib
import json
import pathlib
import re
import sys
import unicodedata
import urllib.request

SCHEMA_VERSION = 1
TEST_WORD = "blockedtestword"
SOURCE_KEYS = {"language", "repository", "commit", "path", "url", "sha256", "license", "credit"}


def normalize(text):
    """SPEC.md section 2's normalized form: NFKC, trimmed, inner whitespace collapsed, lower-cased."""
    return " ".join(unicodedata.normalize("NFKC", text).split()).lower()


def supported_languages(spec):
    for line in spec.read_text(encoding="utf-8").splitlines():
        if line.startswith("- **Supported languages:**"):
            return re.findall(r"`([a-z]{2})`", line.split(".")[0])
    return []


def check_sources(path, langs, download):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        return [f"{path.name}: not valid UTF-8 JSON: {e}"]
    problems = []
    if not isinstance(data, dict) or set(data) != {"$schemaVersion", "sources"}:
        return [f"{path.name}: must be an object with exactly $schemaVersion and sources"]
    if type(data["$schemaVersion"]) is not int or data["$schemaVersion"] != SCHEMA_VERSION:
        problems.append(f"{path.name}: $schemaVersion must be {SCHEMA_VERSION}")
    sources = data["sources"] if isinstance(data["sources"], list) else []
    seen = [s.get("language") for s in sources if isinstance(s, dict)]
    for lang in langs:
        if seen.count(lang) != 1:
            problems.append(f"{path.name}: needs exactly one source for '{lang}' (SPEC.md 4.1), found {seen.count(lang)}")
    for lang in sorted(set(seen) - set(langs), key=str):
        problems.append(f"{path.name}: source for '{lang}', which isn't a supported language")
    for s in sources:
        where = f"{path.name} [{s.get('language') if isinstance(s, dict) else '?'}]"
        if not isinstance(s, dict) or set(s) != SOURCE_KEYS:
            problems.append(f"{where}: must have exactly {', '.join(sorted(SOURCE_KEYS))}")
            continue
        if not re.fullmatch(r"[0-9a-f]{40}", str(s["commit"])):
            problems.append(f"{where}: commit must be a full 40-character commit ID, not a branch or tag")
        if not re.fullmatch(r"[0-9a-f]{64}", str(s["sha256"])):
            problems.append(f"{where}: sha256 must be 64 lower-case hex characters")
        expected = f"https://raw.githubusercontent.com/{s['repository']}/{s['commit']}/{s['path']}"
        if s["url"] != expected:
            problems.append(f"{where}: url must be pinned to the commit: {expected}")
        if not s["license"] or not s["credit"]:
            problems.append(f"{where}: license and credit are required")
        if download and s["url"] == expected:
            try:
                with urllib.request.urlopen(s["url"], timeout=30) as r:
                    body = r.read()
            except Exception as e:  # report and carry on, so every source is checked
                problems.append(f"{where}: download failed: {type(e).__name__}")
                continue
            if hashlib.sha256(body).hexdigest() != s["sha256"]:
                problems.append(f"{where}: downloaded file doesn't match its sha256")
            else:
                try:
                    body.decode("utf-8")
                except UnicodeDecodeError:
                    problems.append(f"{where}: downloaded file isn't UTF-8")
    return problems


def read_entries(path, need_reason):
    """(entries, problems) for extra.txt or allow.txt. Comments start with #; allow.txt entries need one."""
    problems, entries = [], []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as e:
        return [], [f"{path.name}: can't read as UTF-8: {type(e).__name__}"]
    for n, line in enumerate(lines, 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        entry, _, reason = line.partition("#")
        entry = entry.strip()
        where = f"{path.name}:{n}"
        if entry != normalize(entry):
            problems.append(f"{where}: not in normalized form (NFKC, lower-case, single spaces): expected '{normalize(entry)}'")
        if need_reason and not reason.strip():
            problems.append(f"{where}: needs ' # ' and a reason")
        if not need_reason and reason.strip():
            problems.append(f"{where}: comments go on their own line")
        if entry in entries:
            problems.append(f"{where}: duplicate entry '{entry}'")
        entries.append(entry)
    return entries, problems


def main():
    args = [a for a in sys.argv[1:] if a != "--download"]
    download = "--download" in sys.argv[1:]
    root = pathlib.Path(args[0] if args else pathlib.Path(__file__).resolve().parent.parent)
    langs = supported_languages(root / "SPEC.md")
    if not langs:
        print("SPEC.md: couldn't find the 'Supported languages' line in section 4.1")
        return 1
    mod = root / "moderation"
    problems = check_sources(mod / "sources.json", langs, download)
    extra, p = read_entries(mod / "extra.txt", need_reason=False)
    problems += p
    allow, p = read_entries(mod / "allow.txt", need_reason=True)
    problems += p
    if TEST_WORD not in extra:
        problems.append(f"extra.txt: must contain {TEST_WORD}, which the conformance suite uses")
    if TEST_WORD in allow:
        problems.append(f"allow.txt: must never contain {TEST_WORD}; it has to stay blocked")
    for entry in sorted(set(extra) & set(allow)):
        problems.append(f"'{entry}' is in both extra.txt and allow.txt")
    for p in problems:
        print(p)
    print(f"{len(langs)} sources{' downloaded and' if download else ''} checked, "
          f"{len(extra)} extra, {len(allow)} allowed, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
