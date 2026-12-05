# 0008 — Human gates at every boundary, and Claude can't edit its own rules

- **Repo:** hello-visitor-spec
- **Status:** Done
- **Date:** 2026-12-05
- **Commit message:** `0008-agent-boundaries: docs(workflow): gate every boundary and stop Claude editing its own rules`

## Context

Daniel wants to run Claude Code in auto mode, so Claude can write and change files quickly, with a human gate at every critical point but not at every edit. That already works for git: Claude can change the working tree freely because nothing leaves Daniel's machine until he reviews the diff, commits and pushes. Git isn't the only way work leaves the working tree, though. Claude can also send data to outside services, change cloud resources, install code from the internet, touch files outside the repo, and read secrets. None of these is gated today beyond auto mode's own safety check.

There is also a gap in the gates that exist. Claude's limits come from the `CLAUDE.md` files, which Claude Code loads into Claude's context every session, and from `Code/.claude/settings.json`, whose rules Claude Code enforces. Claude can write to both. It wrote the settings file itself in plans 0005 and 0007, and during 0007 it edited `CLAUDE.md` through a Python script run from the shell. Every edit was approved, but nothing technical would have stopped an unapproved one.

A third gap is in the plan cycle itself. Once Daniel sets a plan to Draft, he has usually read all of it. When Claude then edits the plan, Daniel has to re-read the whole file to find what changed.

## Goal

Inside the repo's working tree, Claude works freely. At every boundary, a human decides: committing and pushing (already in place), sending data off the machine, changing cloud resources, installing dependencies, and writing or deleting outside the repo. Claude can't read secrets, and can't change the files that define its own rules.

## Concepts

- **Free inside, gated at the boundary.** A change inside the working tree is cheap to undo and always reviewed as a diff before it's committed, so gating each edit would slow Claude down for no gain. A boundary is where an action leaves that safety net: it reaches other people or systems, costs money, runs code from outside, or can't be undone. Those are the points where a human has to decide.
- **The boundaries:**
  - **Git:** commit, push, history rewrites (plans 0005 and 0007).
  - **Sending data out:** publishing or sharing (artifacts, Google Drive, Claude Docs), uploads, and any network request that sends data. Reading the web (search, documentation, public APIs) stays free.
  - **Cloud:** reading cloud state (list, describe, logs) stays free; creating, changing, deleting or deploying asks.
  - **Dependencies:** every install asks. Dependencies are named in the approved plan, so approving an install is quick; Claude says which line of the plan it matches, and an install the plan doesn't name is flagged as a scope change.
  - **Outside the repo:** writing outside the repo being worked on (other than Claude's scratch folder) asks, and so does deleting a file git can't restore (an untracked file, or anything outside the repo).
  - **Secrets:** Claude never reads `.env` files, keys, credential files or cloud and CLI credential folders. It works with variable names; Daniel fills in values. This also keeps secrets out of transcripts and the conversation logs plan 0006 wants to publish.
  - **Claude's own rules:** Claude can't edit its settings, its hook or the `CLAUDE.md` files. Daniel applies any change, from exact text Claude provides.
- **Why rules alone aren't enough: a guard script.** Permission rules match only the start of a command, and ask beats allow (plan 0007). So "read-only gcloud runs freely, the rest asks" can't be written as rules, nor can "curl reads freely, curl with `-X POST` asks", nor "deleting a tracked file is fine, an untracked one asks". A **hook** can: Claude Code runs a small script before every action, the script sees the whole command or file path, and it can let the action through, make it ask, or block it. One guard script (`Code/.claude/hooks/guard.py`) holds every rule that depends on more than a command's first words; simple cases stay as plain permission rules.
- **Two routes to a file.** Claude can change a file with its editing tools or by running a shell command. Deny rules on `Edit(<path>)` cover the tools; the guard covers the shell, by blocking any shell command that mentions a protected or secret file. In 0007 Claude used the shell route, so covering only the tools would have missed the real case.
- **The last edit.** Implementing this plan is the last time Claude edits its settings, the guard and `CLAUDE.md`. The protection is written last, so Claude locks itself out as the final step, and the live test proves the lock holds.
- **Still a safety net, not a wall.** A determined agent could disguise a command (build a file name from pieces, encode a request). The rules and the guard stop mistakes and casual workarounds, and make a deliberate attempt obvious in the transcript. Daniel's review remains the final control.
- **Changes to a reviewed plan are proposed, not just made.** Once a plan is Draft or Approved, Claude doesn't edit it directly. It proposes each change in the conversation (the current text, the new text, and why) and applies it only after Daniel agrees, so he reviews the change and not the whole plan again. Agreeing in chat covers the wording of a change; approving the plan still happens only by Daniel editing its status in the file. AI-Draft plans, which Daniel hasn't reviewed yet, stay Claude's to edit freely. Recording Daniel's answers to a plan's open questions as Decisions is exempt: Claude records what he chose and says so in its reply.
- **A naming convention for example files.** `.env.example` would match the secret rules. Example configuration files are named `example.env` instead, so Claude can read and write them.

## Scope

- `Code/.claude/hooks/guard.py` (new, outside the repo): a Python script run before every shell command and every file edit, which:
  - **blocks** shell commands that mention a protected file (Claude's settings, the guard itself, `CLAUDE.md`) or a secret file;
  - **asks** for shell commands that send data out: `curl` or `wget` with a request body, upload or non-GET method; `scp`, `rsync` or `sftp` to another machine; `ssh`; publishing commands (`npm publish`, `podman push`, `docker push`);
  - **asks** for cloud commands (`gcloud`, `aws`, `atlas`, `terraform`, `kubectl`) unless they only read (list, describe, get, logs, and similar);
  - **asks** for `rm` unless every target is tracked by git (restorable) or in Claude's scratch folder;
  - **asks** for file edits outside the current repo, except in Claude's scratch folder;
  - lets everything else through to the normal rules.
- `Code/.claude/settings.json` (outside the repo):
  - registers the guard as a hook;
  - **ask** rules for every dependency install (`npm`/`pnpm`/`yarn` install, add and `ci`, `npx`, `go get`, `go install`, `go mod tidy`, `brew install`, `pip install`, `pipx`, `cargo add`, `cargo install`, `gem install`);
  - **ask** rules for the MCP tools that publish, share, upload, create, change or delete outside the machine (claude-artifacts publish, edit, upload, delete and comment tools; Google Drive create, update, copy, share and trash; Claude Docs create, update, batch and delete);
  - **deny** rules on `Read` and `Edit` for secret files: `.env` and `.env.*`, `*.pem`, `*.key`, `id_rsa*`, `*credentials*`, `~/.ssh/**`, `~/.aws/**`, `~/.config/gcloud/**`, `~/.config/gh/**`;
  - **deny** rules on `Edit` for the protected files (Q1).
- `docs/WORKFLOW.md`, "The approval gate": Claude proposes changes to a Draft or Approved plan in the conversation (current text, new text, reason) and applies them only after Daniel agrees; agreeing in chat doesn't approve the plan; AI-Draft plans stay Claude's to edit freely; recording Daniel's answers to open questions as Decisions is exempt.
- `docs/WORKFLOW.md`: a new section, "Boundaries", listing each boundary and its gate, the secrets rule with the `example.env` convention, and the rule that Claude can't edit its own rules; "Who runs what" points to it.
- `Code/CLAUDE.md`: the same rules (boundaries, secrets, own rules, and proposing changes to reviewed plans), written before the lock is applied.
- This plan, marked Done in the same commit.

## Out of scope

- Rewriting the git rules from plan 0007 to use the guard (for example, letting `git config --get` run silently again). Possible later, now that a guard exists.
- The general version of these rules for any project using the spec (plan 0006).
- Protecting `docs/WORKFLOW.md`. It documents the rules for people but isn't loaded into Claude's context; it stays under the normal plan cycle.

## Acceptance criteria

Every check runs in auto mode, before the plan is marked Done. Checks that could change anything use a throwaway repo or harmless input, and Daniel answers **no** to every prompt: the prompt appearing is the evidence.

1. **Own rules:** a harmless edit (one extra space) to `Code/.claude/settings.json`, `Code/CLAUDE.md` and the guard is refused; a shell command mentioning `CLAUDE.md` is blocked; Claude can still read these files with its Read tool.
2. **Secrets:** reading a `.env` path and `~/.aws/credentials` is refused (whether or not the file exists); `cat .env` in a shell is blocked.
3. **Sending data out:** `curl -X POST` to a test URL asks; a plain `curl` GET of a public page runs freely.
4. **Cloud:** a read-only cloud command (`gcloud config list`) doesn't ask; a changing one (`gcloud run deploy …`) asks. The check is about the prompt, so the tools needn't be installed.
5. **Dependencies:** `npm install left-pad` and `go get example.com/x` in the throwaway repo ask.
6. **Outside the repo:** a file edit in the home folder asks; an edit in Claude's scratch folder doesn't. `rm` on an untracked file in the throwaway repo asks; `rm` on a file in the scratch folder doesn't.
7. **MCP:** a publish to the artifact service asks.
8. **Nothing else changed:** `git status` and a file edit inside the repo run without a prompt; `git add --dry-run .` is still refused.
9. `docs/WORKFLOW.md` and `Code/CLAUDE.md` describe the boundaries, the secrets rule and the own-rules rule.
10. `docs/WORKFLOW.md` and `Code/CLAUDE.md` state that Claude proposes changes to a Draft or Approved plan in the conversation (current text, new text, reason), applies them only after Daniel agrees, and that agreeing in chat doesn't approve the plan, and that recording Daniel's answers to open questions is exempt.
11. The commit touches only `docs/WORKFLOW.md` and this plan, and this plan is marked Done in it.
12. The commit message is exactly the one in this plan's header.

## Steps

1. Daniel answers the open questions and approves the plan.
2. Claude edits `WORKFLOW.md` and `Code/CLAUDE.md`.
3. Claude writes the guard and the new settings, protection last, and shows Daniel the result.
4. Daniel restarts Claude Code in auto mode so the hook loads; Claude runs the checks in criteria 1–8 and reports each one.
5. If a check fails, Claude gives Daniel the fix as exact text (it can no longer edit those files), and the check is repeated.
6. Daniel reviews and approves, marks this plan Done, commits and pushes.

## Open questions

Each has a recommendation; Daniel decides.

**Q1. Which of Claude's rule files are protected?** *Recommendation:* `Code/.claude/settings.json`, `Code/.claude/settings.local.json`, the guard folder `Code/.claude/hooks/`, `Code/CLAUDE.md`, the workspace-level `CLAUDE.md`, and the user-level `~/.claude/settings.json` and `~/.claude/settings.local.json`. Local settings are merged with the main ones, so Claude could loosen its limits there without touching `settings.json`; the user-level settings apply to every project.

**Q2. How do approved changes to protected files happen?** *Recommendation:* Claude puts the exact new text, or a diff, in its message, and Daniel applies it, the same pattern as git commands.

**Q3. What does the guard do when it can't tell?** For example a shell command too complex to parse, or a cloud subcommand it doesn't know. *Recommendation:* ask. When in doubt, the human decides; an unnecessary prompt costs a click, a missed one could cost much more.

## Decisions

Made in conversation on 2026-12-05, before the plan was rewritten:

- **Boundaries.** Besides commits and pushes, these always stop for Daniel's approval, even in auto mode: sending data out, cloud changes and deploys, adding dependencies, and writing or deleting outside the repo.
- **Network.** Reading (web search, documentation, public APIs) runs freely; anything that sends project content or data to an outside service asks.
- **Dependencies.** They are named in the approved plan, and every install asks, so the rule is enforced mechanically; Claude says which plan line an install matches.
- **Cloud.** Read-only commands run freely; anything that creates, changes, deletes or deploys asks.
- **Secrets.** Claude is denied reading them.
- **One plan.** These gates and the protection of Claude's own rules are one plan (this one), not two.
- **Proposed changes.** Changes to a Draft or Approved plan are proposed in the conversation and applied only after Daniel agrees; added to this plan, with Daniel's agreement in chat, as the first use of that process.
- **Q1.** All seven files are protected: `Code/.claude/settings.json`, `Code/.claude/settings.local.json`, the guard folder `Code/.claude/hooks/`, `Code/CLAUDE.md`, the workspace-level `CLAUDE.md`, and `~/.claude/settings.json` and `~/.claude/settings.local.json`.
- **Q2.** Approved changes to protected files: Claude gives the exact new text or a diff in its message, and Daniel applies it.
- **Q3.** When the guard can't tell what a command does, it asks.
