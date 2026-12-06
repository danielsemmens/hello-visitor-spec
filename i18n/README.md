# Greeting translations

One file per supported language (`SPEC.md` 4.1). Every stack copies these files in at build time and must not edit them, so every stack greets identically and the conformance suite can compare greetings exactly.

## Format

```json
{
  "$schemaVersion": 1,
  "greeting": {
    "morning": "Good morning, {name}!",
    "afternoon": "Good afternoon, {name}!",
    "evening": "Good evening, {name}!",
    "night": "Good evening, {name}!"
  },
  "greetingAnonymous": {
    "morning": "Good morning!",
    "afternoon": "Good afternoon!",
    "evening": "Good evening!",
    "night": "Good evening!"
  }
}
```

- `greeting.<timeOfDay>` is used when the visitor has a name: `{name}` is replaced by it.
- `greetingAnonymous.<timeOfDay>` is used, as is, when there is no name. A separate greeting avoids a word for "visitor", which is gendered in French and German.
- `$schemaVersion` changes only if this format changes.

## Rules

- UTF-8, NFC-normalized, no control or format characters, no leading or trailing spaces.
- Every `greeting` template contains `{name}` exactly once; `greetingAnonymous` templates contain no placeholder.
- Each file says what a native speaker would actually say at that time of day, even when two times share a phrase. English and French have no night-time greeting ("Good night" and "Bonne nuit" are said when leaving), so `night` uses the evening one.
- Typography is part of the language: Spanish opens with `¡`; French puts a narrow no-break space (U+202F) before `!`, `?`, `:` and `;`; English, German and Portuguese put no space there.

`scripts/check_i18n.py` checks every rule that doesn't depend on meaning, in CI on every push. It can't tell whether the wording is right; that's what review is for.

## Review status

The translations were drafted with AI assistance (Claude).

| Language | File | Status |
|---|---|---|
| English | `en.json` | Reviewed by Daniel |
| Spanish | `es.json` | Reviewed by Daniel |
| French | `fr.json` | AI-drafted, not yet reviewed by a native speaker |
| German | `de.json` | AI-drafted, not yet reviewed by a native speaker |
| Portuguese | `pt.json` | AI-drafted, not yet reviewed by a native speaker |

Spanish and Portuguese use wording common to all regions (Spain and Latin America; Portugal and Brazil). A regional file such as `es-MX` or `pt-BR` would be added only if a real difference appears.

## Adding a language

1. Add the code to the "Supported languages" line in `SPEC.md` 4.1 (a minor spec version).
2. Add `<code>.json` in this folder, following the format and rules above.
3. Run `python3 scripts/check_i18n.py`.
4. Add a row to the review status table.
