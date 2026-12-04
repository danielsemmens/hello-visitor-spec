# 0003 — Stop crediting Claude in commit messages

- **Repo:** hello-visitor-spec
- **Status:** Done
- **Date:** 2026-12-03
- **Commit message:** `0003-no-ai-trailer: docs(workflow): stop adding Co-Authored-By trailers`

## Context

Since 0001, every commit message has ended with a `Co-Authored-By: Claude …` line, as required by `docs/WORKFLOW.md` and the plan template. Daniel reviews, approves and commits every change and is accountable for all of it. Claude is a tool in that process, like IntelliJ, git or gh, none of which are credited in commits.

## Goal

Commit messages no longer include a `Co-Authored-By: Claude` line, and the working agreement says so. The repo still discloses, in one place, that the code is written with AI assistance.

## Concepts

- **Commit trailers.** `Co-Authored-By:` is a git trailer, a `Key: value` line at the end of a commit message. GitHub reads it and shows the named person as a co-author on the commit. It implies shared authorship and, by extension, shared responsibility.
- **Accountability vs. disclosure.** Accountability is who answers for the code: the person who approves and commits it. Disclosure is being open about how it was made. The two are separate: the README's statement that the code is written with AI assistance is the disclosure, and it stays. The plans in `docs/plans/` show how each decision was reached, which says more about the collaboration than an identical trailer on every commit.
- **History is not rewritten.** Commits `9fd77b9` (0001) and `18b3241` (0002) keep their trailers. Removing them would mean rewriting and force-pushing a public repo; the change applies from this commit on. Done plans 0001 and 0002 also stay as written, since they record what was true then.

## Scope

- `docs/WORKFLOW.md`: remove the rule that every commit message ends with a `Co-Authored-By: Claude …` line; state that commits carry no AI co-author trailer, with the reason.
- `docs/plans/TEMPLATE.md`: remove the same rule from the header comment.
- This plan, marked Done in the same commit.
- Outside the repo (not part of the commit): Claude updates the "Commits" section of `CLAUDE.md` in the Code folder to match.

## Out of scope

- Rewriting commits `9fd77b9` and `18b3241`.
- Editing Done plans 0001 and 0002.
- `README.md`'s AI-assistance statement, which stays (see Q1).

## Acceptance criteria

1. `docs/WORKFLOW.md` and `docs/plans/TEMPLATE.md` no longer require a `Co-Authored-By` line, and `WORKFLOW.md` says commits carry no AI co-author trailer.
2. `README.md` still says the code is written with AI assistance.
3. `CLAUDE.md` in the Code folder no longer asks for a `Co-Authored-By` line.
4. The commit touches only `docs/WORKFLOW.md`, `docs/plans/TEMPLATE.md` and this plan, and this plan is marked Done in it.
5. The commit message is exactly the one in this plan's header, with no `Co-Authored-By` line.

## Steps

1. Daniel answers the open question.
2. Daniel sets this plan's status to Approved in the file.
3. Claude edits `WORKFLOW.md`, `TEMPLATE.md` and `CLAUDE.md`.
4. Daniel reviews and approves the changes.
5. Daniel marks this plan Done, commits and pushes.

## Open questions

**Q1. Keep the README's AI-assistance statement?** *Recommendation:* keep it. It is the disclosure; the trailer was only credit. Showing AI-assisted development is part of this project's purpose.

## Decisions

- **Q1.** Keep the README's statement that the code is written with AI assistance, unchanged.
