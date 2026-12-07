# The word filter's lists

Names and messages containing a blocked word are rejected with `422` (`SPEC.md` 4.4). This folder says which words are blocked and how every stack gets them. Not a single real blocked word is committed here: this repo is public, so the external list is referenced, not copied.

## Files

| File | What it holds |
|---|---|
| `sources.json` | One external list per supported language, each pinned to a commit and a SHA-256 checksum, with its licence and credit. |
| `extra.txt` | Our own additions, including the harmless test word `blockedtestword`, which the conformance suite uses. |
| `allow.txt` | Entries removed from the blocked list, for false positives, each with a reason. Empty to start. |

## What a stack does at build time

1. Download each `url` in `sources.json` and compute its SHA-256. If any checksum differs from `sha256`, **fail the build**.
2. Read every downloaded file and `extra.txt` as UTF-8, one entry per line, skipping blank lines (and, in `extra.txt` and `allow.txt`, lines starting with `#`).
3. Normalize every entry as a name is normalized (`SPEC.md` section 2: NFKC, trimmed, single spaces, lower-case). The upstream lists aren't all lower-case.
4. The blocked list is the union of those entries, minus the entries in `allow.txt` (the part of each line before `#`).
5. Match names and messages against it as `SPEC.md` 4.4 describes: whole tokens, on the normalized text.

Stacks credit the list in their README (and anywhere else they display it), as its licence requires:

> Word filter based on the [List of Dirty, Naughty, Obscene, and Otherwise Bad Words](https://github.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words) by its contributors, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Used unmodified.

## Changing the lists

- **Updating the external lists:** change `commit`, `url` and `sha256` for each source to a new upstream commit.
- **Adding our own words:** add a line to `extra.txt`, in normalized form. Keep it harmless: entries here are public.
- **Fixing a false positive:** add the entry to `allow.txt` with ` # ` and the reason.

Any change here changes which requests are rejected, so it bumps the spec's minor version. `scripts/check_moderation.py --download` checks every rule, including the checksums, and runs in CI on every push.
