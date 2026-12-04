# 0007 — Close the auto-mode permission gap and tidy the plan rules

- **Repo:** hello-visitor-spec
- **Status:** Done
- **Date:** 2026-12-03
- **Commit message:** `0007-workflow-fixes: fix(workflow): add an ask list for auto mode and tidy plan rules`

## Context

Plan 0005 promised three tiers for Claude's git and gh commands: allowed commands run without asking, denied commands are refused, and anything unlisted makes Claude ask Daniel first. Its live test, run after the commit was pushed, showed the third tier doesn't hold in Claude Code's auto mode: `git switch main` ran without a prompt, because in auto mode unlisted commands are judged by an automatic safety check instead of by Daniel. Nothing changed (Claude was already on `main`), but `WORKFLOW.md` promises more than the settings deliver. Criterion 5 of plan 0005 therefore failed, although the plan is marked Done.

Three smaller items came up along the way:

- **Plan-only commit messages** have started using a verb (`plan(workflow): add …`, `plan(workflow): update …`), but `WORKFLOW.md` still documents the format without one.
- **Changing an approved plan.** During 0004, Claude nearly implemented a plan whose approved text no longer matched what had been agreed. There is no rule for what happens when an Approved plan's content has to change.
- **A stale record.** Plan 0004's decision on Q5 says "0005 stays Draft", but 0005 was pushed as AI-Draft in `6d4aa8c`. 0004 is Done, so its text stays as it is; this plan records the correction.

## Goal

Every changing git and gh command Claude might run is either denied or explicitly set to ask, so the rules hold in auto mode too, and `WORKFLOW.md` describes what the settings actually do. The plan-only commit format and the rule for changing approved plans are written down.

## Concepts

- **Auto mode and the "unlisted" tier.** In default mode, a command matching no rule makes Claude Code ask the user. In auto mode, it is judged by a classifier, which allows actions it considers safe. So "unlisted means ask" is only true outside auto mode. An explicit **ask** rule is different: it states that this command must be confirmed by the user. Whether ask rules force a prompt in auto mode is what this plan's live test checks before anything relies on it.
- **Rule precedence.** Deny beats ask, and ask beats allow (confirmed by this plan's live test: `git switch -c` and `git branch -a`, both allowed, prompted once `git switch *` and `git branch *` were on the ask list). That rules out catch-all ask rules like `git *`, which would make every allowed command ask. It also means that for four command families (`switch`, `branch`, `config`, `remote`) the read-only or allowed forms can't be separated from the changing ones: permission rules only match the start of a command, so there's no way to write "`git config` except `--get`", and `git switch <any branch>` can't be listed in advance. For those four, safety wins: the whole family asks.
- **Fail-safe fallback.** If ask rules don't force a prompt in auto mode, the remaining option is to turn auto mode off for this folder (`disableAutoMode`), which guarantees the third tier at the cost of convenience everywhere else (Q2).
- **A failed criterion after Done.** The workflow says a plan is Done when every acceptance criterion holds. 0005 was committed and pushed before its live test ran, so it is marked Done with one criterion failing. Rather than reopen a Done plan, this plan fixes the gap and records it; the lesson (run live checks before marking Done) is recorded here too.

## Scope

- Claude Code settings (`.claude/settings.json` in the Code folder, outside the repo):
  - an **ask** list with the changing commands that are neither allowed nor denied:
    - **git:** `switch`, `config`, `remote`, `branch` (each as a whole family, see Concepts), `worktree`, `submodule`, `notes`, `bisect`, `init`, `clone`.
    - **gh:** `api`, `auth`, `repo clone`, `repo fork`, `repo sync`, `pr checkout`, `label`, `gist`, `extension`.
  - the **allow** list loses the rules the ask list now overrides (`switch -c`, the `branch` listing forms, `config --get`, `remote -v`), so the settings say what really happens, and gains `git for-each-ref`, so Claude can still list branches without a prompt (`git rev-parse --abbrev-ref HEAD`, already allowed, gives the current branch).
- `docs/WORKFLOW.md`:
  - "Who runs what": the allowed list is updated (no `switch -c`, `branch` listing, `config --get` or `remote -v`; adds `for-each-ref`); creating a plan's branch stays Claude's job, but `git switch -c` now asks Daniel to confirm each time; the enforcement bullet describes all three lists (allow, ask, deny), that ask beats allow, and that ask rules prompt even in auto mode;
  - "The approval gate": if Claude changes an Approved plan's content, Claude sets it back to Draft and Daniel re-approves it;
  - "Commit messages": plan-only commits are `plan(<scope>): <verb> NNNN-slug[, NNNN-slug…]`, with verb `add`, `update` or `abandon`; no status in the message;
  - "The cycle", step 5: live checks in the acceptance criteria run before the plan is marked Done.
- `docs/plans/TEMPLATE.md`: the plan-only commit format in the header comment gains the verb.
- `CLAUDE.md` in the Code folder: the same rules.
- This plan, marked Done in the same commit.

## Out of scope

- Editing plans 0004 or 0005; their corrections are recorded in this plan's Context.
- The longer-term home of the permission settings (plan 0006).

## Acceptance criteria

1. In a Claude Code session in auto mode, started in the Code folder after the new settings are in place: `git status` and `git for-each-ref` run without a prompt, `git add --dry-run .` is refused, and `git switch main` and `git switch -c` ask Daniel. Commands that change anything are tested in a throwaway repo, not in a real one.
2. The settings' ask list contains every command listed under Scope, and no allow rule is overridden by an ask or deny rule (every allow rule takes effect).
3. `docs/WORKFLOW.md` describes the allow, ask and deny lists and how they behave in auto mode.
4. `docs/WORKFLOW.md` states that an Approved plan whose content Claude changes goes back to Draft for re-approval.
5. `docs/WORKFLOW.md` and `docs/plans/TEMPLATE.md` give the plan-only commit format with a verb (`add`, `update`, `abandon`).
6. `docs/WORKFLOW.md` says live checks run before a plan is marked Done.
7. `CLAUDE.md` in the Code folder matches.
8. The commit touches only `docs/WORKFLOW.md`, `docs/plans/TEMPLATE.md` and this plan, and this plan is marked Done in it, after criterion 1 has passed.
9. The commit message is exactly the one in this plan's header.

## Steps

1. Daniel reviews the plan (Draft) and answers the open questions.
2. Daniel sets this plan's status to Approved.
3. Claude writes the ask list and edits `WORKFLOW.md`, `TEMPLATE.md` and `CLAUDE.md`.
4. Daniel restarts Claude Code in auto mode; Claude runs the check in criterion 1, and the result is reported before anything is committed.
5. Daniel reviews and approves, marks this plan Done, commits and pushes.

## Open questions

Each has a recommendation; Daniel decides.

**Q1. Anything to add to the ask list?** *Recommendation:* the list under Scope, which covers every changing git and gh command that is neither allowed nor denied today and that Claude could plausibly run. Others can be added when they come up.

**Q2. If ask rules don't force a prompt in auto mode?** Options: (a) turn auto mode off for the Code folder (`disableAutoMode`); (b) move the ask-list commands to the deny list, so Claude can never run them and Daniel always does; (c) accept the gap and say so in `WORKFLOW.md`. *Recommendation:* (b). It keeps auto mode for everything else, and none of these commands is one Claude needs; Daniel can run them himself, as he does every other changing command.

## Decisions

- **Q1.** The ask list is the one under Scope, as written.
- **Q2.** If ask rules don't force a prompt in auto mode, the ask-list commands move to the deny list, and the live test is repeated. (The live test showed ask rules do prompt in auto mode, so this fallback isn't needed.)
- **Q3** (raised by the live test). For `switch`, `branch`, `config` and `remote`, where allowed and changing forms can't be told apart by a permission rule, the whole family asks. The overridden allow rules are removed, and `git for-each-ref` is allowed for listing branches.
