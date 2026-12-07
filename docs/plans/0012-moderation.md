# 0012 — The word filter's lists: moderation/

- **Repo:** hello-visitor-spec
- **Status:** Done
- **Date:** 2026-12-06
- **Commit message:** `0012-moderation: feat(moderation): add the word filter's sources and test word`

## Context

`SPEC.md` 4.4 defines the word filter: names and messages containing a blocked word are rejected with `422`. The blocked words are the union of an external open list, the [List of Dirty, Naughty, Obscene, and Otherwise Bad Words](https://github.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words) (LDNOOBW), referenced in `moderation/` at a pinned commit with its SHA-256 checksum, and `moderation/extra.txt`, our own additions, including the harmless test word `blockedtestword` the conformance suite uses. Implementations download the external list at build time and fail the build if the checksum doesn't match. None of `moderation/` exists yet, and `docs/ROADMAP.md` still describes an older idea (`moderation/blocklist.txt`, a list committed to this repo).

## Goal

`moderation/` tells every stack exactly which words to block, and how to get and verify them, without a single real blocked word committed to this public repo; CI checks that the pinned sources still download and match their checksums.

## Concepts

- **Why reference the list instead of copying it.** Committing LDNOOBW would put hundreds of slurs and obscenities into a public portfolio repo, where they'd show up in search and code review. A reference (URL, commit, checksum) gives every stack the same list without that. It also keeps the licence simple: LDNOOBW is CC BY 4.0, which requires credit, and the reference carries it.
- **Pinning is supply-chain safety.** A branch such as `master` can change at any time, and a tag can be moved. A commit ID names one exact version, and a SHA-256 checksum proves the downloaded bytes are that version. If either upstream or the network changes the file, every build fails loudly instead of silently filtering a different list. This is the same idea as pinning the GitHub Actions in plan 0009 to commits.
- **Whole words on the normalized form.** Matching happens on whole words of the normalized text (NFKC, lower-case, `SPEC.md` section 2), so "Scunthorpe" doesn't match a blocked word inside it, and "ＢＬＯＣＫＥＤＴＥＳＴＷＯＲＤ" (full-width letters) is caught as "blockedtestword". LDNOOBW also has multi-word phrases, which match as a sequence of whole words. The filter remains a deterrent, not moderation: misspellings and spacing get past it, as `SPEC.md` says.
- **Lists per language, filtered together.** LDNOOBW has a file per language. A visitor's name isn't tied to the language they browse in, so the union of the supported languages' lists applies to every name and message. The cost is cross-language false positives: a harmless word in one language can be blocked in another (Q2).
- **The check, like plan 0011's.** A standard-library script validates the reference file and `extra.txt` (format, NFKC lower-case, one entry per line, no duplicates, `blockedtestword` present). In CI it also downloads each pinned file and verifies its checksum, so a broken reference fails here, on the change that broke it, not in every stack's build. Downloading is reading the web, which plan 0008 allows.

## Scope

- `moderation/sources.json` (new): for each list, the URL at the pinned commit, the commit ID, the path, the SHA-256 checksum, and the licence and credit line.
- `moderation/extra.txt` (new): our own additions, one per line, `#` comments allowed; at least `blockedtestword`.
- `moderation/allow.txt` (new): entries removed from the blocked list after it's built, one per line, each followed by `#` and the reason; empty to start, apart from a comment explaining the format.
- `moderation/README.md` (new): how a stack uses the lists (download, verify, normalize, match whole words), the credit LDNOOBW's licence requires, and how to change a list.
- `scripts/check_moderation.py` (new): the checks above, plus `allow.txt`'s format (NFKC lower-case, no duplicates, a reason on every entry, and never `blockedtestword`, which must stay blocked for the conformance suite), standard library only.
- `.github/workflows/lint.yml`: a job that runs the check, including the downloads.
- `SPEC.md` 4.4: the file names and the decisions below, with the version bumped per plan 0009's Q5 rule.
- `openapi.yaml`: `info.version` and version mentions, so they stay equal to the spec's.
- `docs/ROADMAP.md`: replace the stale `moderation/blocklist.txt` line.
- This plan, marked Done in the same commit.

## Out of scope

- The filter's code: each stack implements it.
- Conformance tests for the filter (the conformance plan uses `blockedtestword`).
- Real moderation (review queues, reports); `SPEC.md` 8 keeps it out of scope.

## Acceptance criteria

1. `moderation/sources.json` pins each list to a commit ID and a SHA-256 checksum, and the check confirms each download matches, run locally before the plan is marked Done.
2. No real blocked word is committed anywhere in the repo: `extra.txt` contains only `blockedtestword` and other harmless test entries, checked by reading the diff.
3. `scripts/check_moderation.py` passes, and fails on deliberately broken copies (wrong checksum, unpinned URL, a duplicate, an entry that isn't NFKC lower-case, `blockedtestword` missing, an allow-list entry without a reason, `blockedtestword` on the allow-list), run in the scratch folder.
4. `moderation/README.md` explains the build-time steps and gives LDNOOBW's credit as its licence requires.
5. `SPEC.md` 4.4 names the files and matches the decisions; `SPEC.md` and `openapi.yaml` versions are equal, and the contract still lints clean.
6. `docs/ROADMAP.md` no longer mentions `moderation/blocklist.txt`.
7. The CI job runs the check; its first run passes on GitHub.
8. The commit touches only `moderation/`, `scripts/check_moderation.py`, `.github/workflows/lint.yml`, `SPEC.md`, `openapi.yaml`, `docs/ROADMAP.md` and this plan, and this plan is marked Done in it.
9. The commit message is exactly the one in this plan's header.

## Steps

1. Daniel reviews the plan, answers the open questions and approves it.
2. Claude looks up the pinned commit, computes the checksums, and writes the files, the check and the CI job.
3. Claude runs the check, including on broken copies, and reports.
4. Daniel reviews, marks this plan Done, commits and pushes; Claude checks CI and the criteria.

## Open questions

**Q1. Which LDNOOBW files?** Options: (a) English only; (b) the five supported languages (`en`, `es`, `fr`, `de`, `pt`); (c) every language in the repo. *Recommendation:* (b). It matches the languages the site speaks, and visitors write names and messages in those languages most. (c) adds many languages nobody here can judge, and more false positives.

**Q2. An allow-list for false positives?** Some entries in one language are ordinary words or names in another, and some LDNOOBW entries are debatable. Options: (a) no allow-list; a false positive waits for a list change; (b) `moderation/allow.txt`, entries removed from the union after it's built, with a reason per entry. *Recommendation:* (b), empty to start. It's the standard escape hatch, it costs little now, and adding it later would change the filter rule in every stack. It is a new rule in `SPEC.md` 4.4, so the spec goes to `0.4.0`.

**Q3. Reference format?** *Recommendation:* JSON, `{"$schemaVersion": 1, "sources": [{"language": "en", "url": "...", "commit": "...", "path": "en", "sha256": "...", "license": "CC-BY-4.0", "credit": "..."}]}`, so stacks in any language can read it with a standard parser, like the `i18n/` files.

**Q4. When does CI check the downloads?** Options: (a) on every push and pull request; (b) also on a weekly schedule, to notice if upstream disappears even when nobody changes this repo. *Recommendation:* (a) for now. A pinned commit's content can't change, only disappear, and every stack's build would notice that too; a scheduled job can be added when stacks are deployed.

## Decisions

- **Q1.** The LDNOOBW lists for the five supported languages (`en`, `es`, `fr`, `de`, `pt`), applied together to every name and message.
- **Q2.** `moderation/allow.txt`, empty to start: entries are removed from the union after it's built, each with a reason. A new rule in `SPEC.md` 4.4, so the spec goes to `0.4.0`.
- **Q3.** `moderation/sources.json`, JSON with `$schemaVersion`, one entry per list with its language, URL, commit, path, SHA-256, licence and credit.
- **Q4.** CI downloads and verifies the lists on every push and pull request; a weekly check waits until stacks are deployed.
