# Workflow

How every change in the Hello, Visitor repos is made. The code is written with AI assistance (Claude); the decisions, reviews and approvals are Daniel's. This document is the working agreement between them.

## The cycle

Every change goes through the same six steps:

1. **Plan.** Claude writes a plan in `docs/plans/NNNN-short-title.md`, following [`TEMPLATE.md`](plans/TEMPLATE.md), with status AI-Draft. It may be pushed at this point, to keep an idea before anyone has reviewed it. When Daniel reviews it, he sets it to Draft and they discuss it: Claude asks questions, challenges assumptions (including Daniel's) and recommends an option for every open question; Daniel decides.
2. **Approve the plan.** Daniel sets the plan's status to Approved by editing the file himself.
3. **Write the code.** Once the repo uses branches, Claude first creates the plan's branch from an up-to-date `main` (see [Branches](#branches) and [Who runs what](#who-runs-what)). Claude implements exactly what the approved plan describes.
4. **Approve the code.** Daniel reviews the changes before anything is committed.
5. **Commit.** Once every acceptance criterion holds, including any live check (which runs before the plan is marked Done, never after), Daniel marks the plan Done and commits it together with the change (on the plan's branch once the repo uses branches; see [Branches](#branches)).
6. **Push.** Daniel pushes (and, on a branch, merges the pull request), and Claude checks the commit on `main` against each of the plan's acceptance criteria.

## The approval gate

- Claude writes plans with status **AI-Draft** only.
- Only Daniel changes a plan's status after that: to **Draft** once he has reviewed it, and to **Approved**, only by editing the plan file himself. He may go straight from AI-Draft to Approved. Approval given in chat doesn't count.
- Before implementing anything, Claude reads the plan file and must see **Approved**. If the file says anything else, including AI-Draft or Draft, Claude does not implement the plan.
- Daniel also sets **Done** and **Abandoned**.
- **If an Approved plan has to change.** When Claude changes the content of an Approved plan (for example because implementation shows part of it can't be done as written), Claude sets its status back to **Draft** and Daniel re-approves it. Approval covers the text as it stood when Daniel approved it, not a later version.
- **Changes to a reviewed plan are proposed first.** Once a plan is Draft or Approved, Claude doesn't edit it directly. It proposes each change in the conversation (the current text, the new text, and why) and applies it only after Daniel agrees, so Daniel reviews the change and not the whole plan again. Agreeing in chat covers the wording of a change; approving the plan still happens only by Daniel editing its status in the file. AI-Draft plans stay Claude's to edit freely, and recording Daniel's answers to open questions as Decisions is exempt.

The gate exists so that the written plan, not the conversation, is the record of what was agreed, and so that nothing is built that Daniel hasn't explicitly signed off.

## Plan statuses

| Status | Meaning | Set by |
|---|---|---|
| **AI-Draft** | Written by Claude, not yet reviewed by Daniel: an idea worth keeping. May be pushed. | Claude |
| **Draft** | Reviewed by Daniel, still under discussion. Open questions may remain. | Daniel, by editing the file |
| **Approved** | Every open question has a decision; implementation may start. | Daniel, by editing the file |
| **Done** | Implemented, and every acceptance criterion holds. Set in the same commit as the implementation. | Daniel |
| **Abandoned** | Will not be implemented. The plan's "Reason abandoned" field says why, and what replaces it, if anything. | Daniel |

Plans are never deleted: an abandoned plan stays in `docs/plans/` as a record of the decision.

## Commit messages

- **Implementation commits:** `NNNN-slug: type(scope): summary`, e.g. `0001-bootstrap: docs(roadmap): add roadmap, plan template and license`. The prefix links the commit to its plan; the rest follows [Conventional Commits](https://www.conventionalcommits.org/) (`feat`, `fix`, `docs`, `test`, `ci`, `refactor`, `chore`). The plan is marked Done in this commit.
- **Plan-only commits:** adding or updating plan documents in any status, including AI-Draft, possibly several at once: `plan(<scope>): <verb> NNNN-slug[, NNNN-slug…]`, with no number prefix, where the verb is `add` (new plans), `update` (changed content or decisions) or `abandon` (set to Abandoned), e.g. `plan(api): add 0003-visits, 0004-stats`. The message doesn't give the plans' status, which is in the files and changes over time. If one commit both adds and updates plans, use the verb that covers most of it, or split it into two commits.
- **No AI co-author trailer.** Commit messages don't include a `Co-Authored-By: Claude` line. Daniel reviews, approves and commits every change and is accountable for all of it; Claude is a tool in that process, like the editor, git or gh, none of which are credited either. The use of AI is disclosed once, in the README, and the plans show how each decision was reached. Commits before plan 0003 still carry the line; history isn't rewritten to remove it.
- If history ever has to be rewritten, push with `git push --force-with-lease`, never `-f`: it refuses to overwrite commits on the remote that you haven't seen.

## Branches

- **Before the switch, work on `main`.** Until a repo reaches its switch-over point, every commit, plan-only or implementation, goes straight to `main`.
- **The switch-over point.** A deployed repo switches as soon as merging to `main` deploys automatically, whatever its version number: from then on, changing `main` means changing production. `hello-visitor-spec`, which is never deployed, switches at the spec's `1.0.0` tag, when stacks start depending on it. Each repo's README records when it switched.
- **After the switch, one branch per plan.** Each plan is implemented on a branch named exactly like its plan file without `.md`: the plan `docs/plans/0012-visit-dedup.md` is implemented on `0012-visit-dedup`. Ticket, plan, branch, pull request and commit then share one identifier.
- **Merging.** The branch is merged into `main` through a pull request, by squash merge, with the plan's commit message as the squashed commit's message. `main` keeps exactly one commit per plan; the branch's individual commits stay in the pull request. Merged branches are deleted automatically (GitHub's "automatically delete head branches").
- **Plan-only commits after the switch** still go straight to `main`. Branch protection on `main` requires a pull request for everything else and lets the repo owner bypass that rule for plan-only commits. Plans change no behaviour and are reviewed in their own cycle, and keeping them on `main` means AI-Draft ideas stay visible and abandoned plans stay on record.
- **Branch protection** is turned on for each repo as a step in the plan that reaches its switch-over point.

## Boundaries

Inside the repo's working tree, Claude works freely: every change there is cheap to undo and is reviewed as a diff before it's committed. At every boundary, where an action leaves that safety net, Daniel decides. This holds in Claude Code's auto mode too.

| Boundary | Gate |
|---|---|
| **Git** | Commit, push and history rewrites are Daniel's (see [Who runs what](#who-runs-what)). |
| **Sending data out** | Publishing or sharing (artifacts, Google Drive, Claude Docs), uploads, and network requests that send data ask Daniel first. Reading the web (search, documentation, public APIs) is free. |
| **Cloud** | Reading cloud state (list, describe, logs) is free. Creating, changing, deleting or deploying asks. |
| **Dependencies** | Dependencies are named in the approved plan. Every install asks; Claude says which line of the plan it matches, and an install the plan doesn't name is a scope change. |
| **Outside the repo** | File edits outside the repo being worked on (other than Claude's scratch folder) ask, and so does deleting a file git can't restore. |
| **Secrets** | Claude never reads `.env` files, keys, credential files or cloud and CLI credential folders. It works with variable names; Daniel fills in the values. Example configuration files are named `example.env`, not `.env.example`, so Claude can read them. |
| **Claude's own rules** | Claude can't edit its permission settings, its guard script or the `CLAUDE.md` files. When an approved plan changes them, Claude gives Daniel the exact text and Daniel applies it. |

**How it's enforced.** Simple cases are Claude Code permission rules: ask rules for dependency installs and for tools that publish or share, deny rules for secrets and for Claude's own rule files. Everything that depends on more than a command's first words (a `curl` that reads vs. one that sends, a read-only `gcloud` vs. a deploy, deleting a tracked file vs. an untracked one, any shell command that mentions a protected or secret file) is decided by a guard script that Claude Code runs before every action. When the guard can't tell what a command does, it asks. Like the git rules, this is a safety net against mistakes, not a wall against a determined agent; Daniel's review remains the final control.

## Who runs what

- **Claude may look, but not change.** Claude may run these read-only commands without asking:
  - **git:** `status`, `log`, `show`, `diff`, `blame`, `for-each-ref` (to list branches), `rev-parse`, `ls-files`, `fetch`.
  - **gh:** `repo view`, `pr list`, `pr view`, `pr checks`, `run list`, `run view`, `issue list`, `issue view`.
- **One exception: creating a plan's branch.** Claude may run `git switch -c <plan-name> origin/main`, which asks Daniel to confirm each time, and only when the plan file says Approved, the working tree is clean, `git fetch` has just run, and the branch name is exactly the plan file name without `.md`. Creating a branch only adds something new, and git refuses to switch if uncommitted changes would be overwritten, so no work can be lost. Claude doesn't push the branch.
- **Other boundaries** (sending data out, cloud, dependencies, outside the repo, secrets, Claude's own rules) are in [Boundaries](#boundaries).
- **Daniel runs everything else,** including `git add`, `git commit` and `git push`, pushing branches, opening and merging pull requests, and any command that changes files, the index, branches, history or the remote. Claude gives him the exact commands, one per code block.
- **Enforced, not just written.** Claude Code's permission settings have three lists. **Allow:** the read-only commands above run without asking. **Ask:** changing commands Claude might plausibly run, such as `git switch`, `git branch`, `git config`, `git remote`, `gh api` and `gh auth`, always ask Daniel first, even in Claude Code's auto mode. **Deny:** commands that commit, push, rewrite history or can destroy work are refused. Deny beats ask, and ask beats allow. Permission rules only match the start of a command, so a read-only form can't be separated from a changing one in the same family (`git config --get` vs. `git config <key> <value>`): for `switch`, `branch`, `config` and `remote` the whole family asks. Anything on no list is, outside auto mode, asked about; in auto mode it is judged by an automatic check, which is why every changing command Claude might run is on the ask or deny list. Post-push checks use `curl` against GitHub's public API rather than `gh api`. The rules are a safety net against mistakes, not a security boundary; this written rule stays the primary control.
- GitHub is the source of truth: every commit is pushed straight away.

## Formatting

- **No hard line breaks in prose.** In Markdown, each paragraph or list item is one line; the editor or browser wraps it to the window. Line breaks inside code blocks and tables are fine.
- Plan header fields (Repo, Status, Date, Commit message) are a bulleted list, so GitHub shows them on separate lines.
