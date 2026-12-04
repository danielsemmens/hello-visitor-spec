# Workflow

How every change in the Hello, Visitor repos is made. The code is written with AI assistance (Claude); the decisions, reviews and approvals are Daniel's. This document is the working agreement between them.

## The cycle

Every change goes through the same six steps:

1. **Plan.** Claude writes a plan in `docs/plans/NNNN-short-title.md`, following [`TEMPLATE.md`](plans/TEMPLATE.md), with status Draft. We discuss it: Claude asks questions, challenges assumptions (including Daniel's) and recommends an option for every open question; Daniel decides.
2. **Approve the plan.** Daniel sets the plan's status to Approved by editing the file himself.
3. **Write the code.** Claude implements exactly what the approved plan describes.
4. **Approve the code.** Daniel reviews the changes before anything is committed.
5. **Commit.** Daniel marks the plan Done and commits it together with the change.
6. **Push.** Daniel pushes, and Claude checks the pushed commit against each of the plan's acceptance criteria.

## The approval gate

- Claude writes plans with status **Draft** only.
- Only Daniel changes a plan's status to **Approved**, and only by editing the plan file himself. Approval given in chat doesn't count.
- Before implementing anything, Claude reads the plan file and must see **Approved**. If the file doesn't say Approved, Claude does not implement the plan.
- Daniel also sets **Done** and **Abandoned**.

The gate exists so that the written plan, not the conversation, is the record of what was agreed, and so that nothing is built that Daniel hasn't explicitly signed off.

## Plan statuses

| Status | Meaning | Set by |
|---|---|---|
| **Draft** | Written, still under discussion. Open questions may remain. | Claude |
| **Approved** | Every open question has a decision; implementation may start. | Daniel, by editing the file |
| **Done** | Implemented, and every acceptance criterion holds. Set in the same commit as the implementation. | Daniel |
| **Abandoned** | Will not be implemented. The plan's "Reason abandoned" field says why, and what replaces it, if anything. | Daniel |

Plans are never deleted: an abandoned plan stays in `docs/plans/` as a record of the decision.

## Commit messages

- **Implementation commits:** `NNNN-slug: type(scope): summary`, e.g. `0001-bootstrap: docs(roadmap): add roadmap, plan template and license`. The prefix links the commit to its plan; the rest follows [Conventional Commits](https://www.conventionalcommits.org/) (`feat`, `fix`, `docs`, `test`, `ci`, `refactor`, `chore`). The plan is marked Done in this commit.
- **Plan-only commits:** adding or updating plan documents in any status, possibly several at once: `plan(subject): plan names`, with no number prefix, e.g. `plan(api): 0003-visits, 0004-stats`.
- **No AI co-author trailer.** Commit messages don't include a `Co-Authored-By: Claude` line. Daniel reviews, approves and commits every change and is accountable for all of it; Claude is a tool in that process, like the editor, git or gh, none of which are credited either. The use of AI is disclosed once, in the README, and the plans show how each decision was reached. Commits before plan 0003 still carry the line; history isn't rewritten to remove it.
- If history ever has to be rewritten, push with `git push --force-with-lease`, never `-f`: it refuses to overwrite commits on the remote that you haven't seen.

## Who runs what

- **Daniel runs all git and gh commands.** Claude writes files and gives the exact commands, one per code block, but never runs git or gh itself.
- GitHub is the source of truth: every commit is pushed straight away.

## Formatting

- **No hard line breaks in prose.** In Markdown, each paragraph or list item is one line; the editor or browser wraps it to the window. Line breaks inside code blocks and tables are fine.
- Plan header fields (Repo, Status, Date, Commit message) are a bulleted list, so GitHub shows them on separate lines.
