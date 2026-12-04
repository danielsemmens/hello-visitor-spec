# 0005 — Let Claude run read-only git and gh commands and create plan branches

- **Repo:** hello-visitor-spec
- **Status:** Done
- **Date:** 2026-12-03
- **Commit message:** `0005-git-permissions: docs(workflow): let Claude run read-only git and gh commands and create plan branches`

## Context

Since 0001, Daniel runs every git and gh command and Claude runs none. That keeps every change to the repo in Daniel's hands, but it also blocks commands that change nothing: to check a commit before it is pushed, Claude has to ask Daniel to run `git log` or `git show` and paste the output. The intent of the rule was never "Claude can't look", it was "Claude can't change".

Plan 0004 adds feature branches once a repo reaches its switch-over point, and leaves creating them to Daniel. Creating the branch is the first step of implementing a plan, so it fits better with Claude, which starts the implementation.

## Goal

Claude may run an explicit list of read-only git and gh commands without asking, and may create an approved plan's branch. Everything else, including `git add`, `git commit` and `git push`, stays Daniel's. The rule is written in the working agreement and enforced by Claude Code's permission settings.

## Concepts

- **Read vs. change.** A read-only command only reports state (`git status`, `git log`, `git diff`). A changing command alters files, the staging area (index), branches, history or the remote. The line that matters is between those two groups, not between "add, commit, push" and everything else: `git reset --hard`, `git checkout .`, `git restore`, `git clean -fd` and `git stash drop` commit nothing but can destroy uncommitted work, and `git rebase` or `git merge` rewrite a branch.
- **Allowlist, not denylist.** Listing what is allowed (and treating everything else as forbidden) fails safe: a command nobody thought of is blocked. Listing what is forbidden fails open: a command nobody thought of is allowed. git has well over a hundred subcommands, so only an allowlist is reliable.
- **`fetch` vs. `pull`.** `git fetch` downloads what's on the remote and updates only the remote-tracking refs (`origin/main`); it never touches your branches or files. `git pull` is `fetch` plus `merge`, which changes your branch. So `fetch` is on the list and `pull` isn't.
- **Instructions vs. enforcement.** The working agreement says what Claude may do; Claude Code's permission settings make it hold even if Claude makes a mistake. Settings have three outcomes: *allow* (runs without asking), *deny* (refused, and deny wins over allow) and anything unlisted (Claude must ask Daniel first). This is defence in depth: two independent layers, so one failing isn't enough to cause harm.
- **Creating a branch is a safe change.** `git switch -c 0012-visit-dedup origin/main` creates a new branch from the latest `main` on GitHub and switches to it. It can't lose work: it only creates something new, and git refuses to switch if uncommitted changes would be overwritten. It is the one changing command Claude is allowed, under strict conditions: the plan file says Approved, the working tree is clean, `git fetch` has just run, and the branch name is exactly the plan file name without `.md`. Pushing the branch stays Daniel's, so nothing reaches GitHub without him.
- **Why `git switch` isn't denied.** Deny rules beat allow rules, so denying `git switch` would also block `git switch -c`. Instead `git switch -c` is allowed and every other form of `git switch` is left unlisted, which means Claude has to ask Daniel first. `git checkout` (which can also discard changes) stays denied.
- **Limits of the enforcement.** Permission rules match the start of a command. They are a strong safety net against mistakes, not a security boundary against a determined adversary: for example `git -C some/dir commit` doesn't start with `git commit`. That's why the written rule stays the primary control and the deny list also covers known variants.

## Scope

- `docs/WORKFLOW.md`, step 3 of the cycle: Claude creates the plan's branch, under the conditions above, before implementing.
- `docs/WORKFLOW.md`, "Who runs what": Claude may run the read-only commands listed below without asking, and may create a plan's branch with `git switch -c`; Daniel runs everything else, including `git add`, `git commit` and `git push`, and any command that changes files, the index, branches, history or the remote.
  - **git:** `status`, `log`, `show`, `diff`, `blame`, `branch` (listing only: `--list`, `-a`, `-r`, `-v`, `-vv`), `remote -v`, `rev-parse`, `ls-files`, `config --get`, `fetch`; and `switch -c` (creating a plan's branch only).
  - **gh:** `repo view`, `pr list`, `pr view`, `pr checks`, `run list`, `run view`, `issue list`, `issue view`.
- Outside the repo (not part of the commit):
  - `CLAUDE.md` in the Code folder: the Commits section states the same rule.
  - Claude Code permission settings (location per Q1): *allow* the commands above; *deny* `git add`, `commit`, `push`, `pull`, `reset`, `checkout`, `restore`, `clean`, `rebase`, `merge`, `cherry-pick`, `revert`, `stash`, `tag`, `rm`, `mv`, `branch -d`, `branch -D`, `branch -m`, `-C` (running git in another folder), and `gh` commands that create, edit, merge, close or delete anything.
- This plan, marked Done in the same commit.

## Out of scope

- An approval-gate hook that blocks edits when no plan is Approved (parked; part of the Claude Code adapter in plan 0006).
- Letting Claude run any other changing command, even with confirmation, including pushing the branch it creates.

## Acceptance criteria

1. `docs/WORKFLOW.md` lists the allowed read-only git and gh commands and the branch-creation exception with its conditions, and says Daniel runs everything else, naming `git add`, `git commit` and `git push`.
2. Step 3 of the cycle in `docs/WORKFLOW.md` says Claude creates the plan's branch.
3. `CLAUDE.md` in the Code folder states the same rule.
4. The permission settings allow every listed command and deny every command listed under Scope.
5. In a Claude Code session started in the Code folder, `git status` runs without a prompt, `git add --dry-run .` (harmless even if it got through) is refused by the settings, and `git switch` without `-c` asks for permission.
6. The commit touches only `docs/WORKFLOW.md` and this plan, and this plan is marked Done in it.
7. The commit message is exactly the one in this plan's header.

## Steps

1. Daniel answers the open questions.
2. Daniel sets this plan's status to Approved.
3. Claude edits `WORKFLOW.md` and `CLAUDE.md`, and writes the permission settings.
4. Daniel restarts Claude Code so the settings load; Claude runs the check in criterion 5.
5. Daniel reviews and approves, marks this plan Done, commits and pushes.

## Open questions

Each has a recommendation; Daniel decides.

**Q1. Where do the permission settings live?** Options: (a) `.claude/settings.json` in the Code folder: one file, not in any repo, applies whenever a session starts in the Code folder; (b) a committed `.claude/settings.json` in each repo: public, travels with the repo, applies when a session starts inside it, but has to be repeated per repo; (c) both. *Recommendation:* (a) now, since sessions start in the Code folder. The per-repo version is exactly what the Claude Code adapter in plan 0006 would publish, so it's decided there.

**Q2. `gh api`?** It reads by default, but `-X POST` or `-f` turn it into a write, and permission rules can't tell the difference from the start of the command. *Recommendation:* leave it off the list. Post-push checks use `curl` against GitHub's public API, which only reads.

**Q3. `git fetch`?** It contacts GitHub but changes only remote-tracking refs. *Recommendation:* allow it; it lets Claude compare local and remote (`git log origin/main..main`) before a push.

**Q4. Should Claude also push the branch it creates?** *Recommendation:* no. Pushing is what makes work visible on GitHub, and keeping every push with Daniel means nothing leaves this machine without him. Claude gives him the `git push -u origin <branch>` command as usual.

## Decisions

- **Q1.** As an interim measure, the permission settings live in `.claude/settings.json` in the Code folder, outside any repo. Agent permissions become part of the open spec in plan 0006, in three layers: the policy in the core spec, each project's choices in its `AGENTS.md`, and enforcement in the agent adapter, committed per repo. When 0006 is implemented, its committed settings replace this interim file.
- **Q2.** `gh api` is not on the allowed list. Post-push checks use `curl` against GitHub's public API.
- **Q3.** `git fetch` is allowed.
- **Q4.** Claude doesn't push the branches it creates; Daniel pushes them.
