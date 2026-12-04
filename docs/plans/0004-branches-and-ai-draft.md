# 0004 — Add an AI-Draft status, and use feature branches after the first release

- **Repo:** hello-visitor-spec
- **Status:** Approved
- **Date:** 2026-12-03
- **Commit message:** `0004-branches-and-ai-draft: docs(workflow): add AI-Draft status and feature branches after first release`

## Context

Two parts of the workflow don't yet fit how it is used.

**Plans can't be shared until they're reviewed.** Every plan Claude writes starts as Draft, and in practice a Draft plan waits locally until Daniel has worked through it. That makes it awkward to sketch an idea with Claude, push it, and come back to it later: a pushed Draft looks as if it has been discussed when it hasn't. Plans 0005 and 0006 are examples of plans written to keep an idea, not to act on it yet.

**Everything is committed straight to `main`.** That is fine while nothing is deployed and nobody depends on `main`. Once a repo has a release in production (and, from Phase 3, every merge to `main` deploys automatically), changing `main` directly means changing production directly, with no pull request to review and no CI result to check first.

## Goal

Claude's plans start as AI-Draft, which can be pushed before Daniel has reviewed them. Once a repo has its first production release, every plan is implemented on a branch named after the plan and merged into `main` through a pull request. Before that, work continues on `main`.

## Concepts

- **AI-Draft vs. Draft.** The status tells a reader how much human attention a plan has had. **AI-Draft:** written by Claude, not yet reviewed by Daniel; an idea worth keeping. **Draft:** Daniel has reviewed it and it is under discussion. In a public repo this is also honest labelling: anyone reading the plans can see which have had human review. Neither status lets Claude implement anything; only Approved does.
- **Trunk-based before release, branches after.** Before the first release, `main` is a work in progress that nobody relies on, and short direct commits are the fastest way to work. After it, `main` is what's deployed. A feature branch keeps unfinished work off `main` until it is reviewed and CI passes, and a pull request gives a place to see the whole change and its checks before it lands.
- **Branch name = plan name.** The branch for `docs/plans/0012-visit-dedup.md` is `0012-visit-dedup`. Ticket, plan, branch, pull request and commit then share one identifier, so any one of them leads to the others.
- **Squash merging keeps one commit per plan.** A branch may collect several commits while the work is reviewed. A squash merge turns them into one commit on `main`, whose message is the plan's commit message, so `main`'s history keeps the one-plan-one-commit shape. The individual commits stay visible in the pull request.
- **Branch protection.** A GitHub setting (rule set) on `main` that requires changes to arrive by pull request and can require CI to pass first. It enforces the branch rule rather than relying on memory.
- **Who does what.** Daniel creates branches, opens and merges pull requests, and pushes, as with every changing git and gh command. Claude can inspect branches and pull requests read-only once plan 0005 allows it.

## Scope

- `docs/plans/TEMPLATE.md`: Status row `AI-Draft | Draft | Approved | Done | Abandoned`, and the header comment explains AI-Draft.
- `docs/WORKFLOW.md`:
  - the cycle and the approval gate: Claude writes plans as AI-Draft; Daniel moves them to Draft once reviewed (Q3); only Approved lets Claude implement;
  - the statuses table gains AI-Draft;
  - AI-Draft plans may be pushed in plan-only commits;
  - a new **Branches** section: the switch-over point (Q1), branch naming, pull requests, squash merging (Q2), plan-only commits after the switch (Q4), branch protection and deleting merged branches.
- Outside the repo (not part of the commit): `CLAUDE.md` in the Code folder says Claude writes plans as AI-Draft and follows the branch rule.
- This plan, marked Done in the same commit.

## Out of scope

- Turning on branch protection for any repo. That happens per repo when it reaches the switch-over point, as a step in the plan for its first release.
- Changing other plans' statuses in this commit. 0006 is set to AI-Draft in its own plan-only commit (Q5).

## Acceptance criteria

1. `TEMPLATE.md`'s Status row lists `AI-Draft | Draft | Approved | Done | Abandoned`.
2. `WORKFLOW.md` defines AI-Draft: Claude writes new plans with it, it means not yet reviewed by Daniel, it may be pushed, and Claude doesn't implement a plan in AI-Draft or Draft.
3. `WORKFLOW.md` says who moves a plan from AI-Draft to Draft.
4. `WORKFLOW.md` states when a repo switches from committing to `main` to feature branches, and that until then work on `main` is fine.
5. `WORKFLOW.md` states that after the switch each plan is implemented on a branch named exactly like the plan file without `.md`, merged by pull request with the plan's commit message, using the chosen merge strategy.
6. `WORKFLOW.md` states how plan-only commits are made after the switch.
7. `CLAUDE.md` in the Code folder matches.
8. The commit touches only `docs/plans/TEMPLATE.md`, `docs/WORKFLOW.md` and this plan, and this plan is marked Done in it.
9. The commit message is exactly the one in this plan's header.

## Steps

1. Daniel answers the open questions.
2. Daniel sets this plan's status to Approved.
3. Claude edits `TEMPLATE.md`, `WORKFLOW.md` and `CLAUDE.md`.
4. Daniel reviews and approves, marks this plan Done, commits and pushes.

## Open questions

Each has a recommendation; Daniel decides.

**Q1. What exactly triggers the switch to branches?** "After v1 is deployed" needs a definition per repo, since the repos reach production at different times and `hello-visitor-spec` is never deployed. Options: (a) per repo, at its first production release; (b) per repo, as soon as merging to `main` deploys automatically (Phase 3 sets this up), even before a "v1"; (c) for the whole project at once, when the first stack is live on the site. *Recommendation:* (b) for deployed repos, because the risk branches protect against starts the moment `main` deploys itself, whatever the version number. For `hello-visitor-spec`, which is never deployed, at the `1.0.0` tag of the spec, when stacks start depending on it not changing. Each repo's README records when it switched.

**Q2. Merge strategy.** Options: squash merge, merge commit, or rebase merge. *Recommendation:* squash merge, with GitHub's "automatically delete head branches" turned on. It keeps one commit per plan on `main` with exactly the plan's commit message, which the acceptance checks rely on; the branch's individual commits stay in the pull request.

**Q3. Who moves a plan from AI-Draft to Draft?** *Recommendation:* Daniel, by editing the file, like every other status change after the first. It's a one-word edit, and it keeps the status an honest signal that a human has reviewed the plan. Daniel may also move a plan straight from AI-Draft to Approved.

**Q4. Plan-only commits after the switch.** Options: (a) push them straight to `main`, with branch protection letting Daniel, as the repo owner, bypass the pull request rule; (b) put each plan on its own branch from the start, so plan and implementation arrive in one pull request; (c) a small pull request for every plan-only commit. *Recommendation:* (a). Plans change no behaviour and don't affect deployment; (b) hides AI-Draft ideas on branches where nobody sees them, and abandoned plans would never reach `main`, losing the record; (c) adds a review step for documents that are reviewed in their own cycle anyway.

**Q5. Plans 0005 and 0006, which are Draft today.** *Recommendation:* leave them as Draft. Daniel has read and discussed both, which is what Draft will mean.

## Decisions

- **Q1.** A deployed repo switches to feature branches as soon as merging to `main` deploys automatically (set up in Phase 3), whatever its version number. `hello-visitor-spec`, which is never deployed, switches at the spec's `1.0.0` tag. Each repo's README records when it switched. Until then, work is committed to `main`.
- **Q2.** Branches are squash-merged, so each plan lands on `main` as one commit with the plan's commit message. GitHub's "automatically delete head branches" is turned on.
- **Q3.** Daniel moves a plan from AI-Draft to Draft by editing the file. He may also move it straight from AI-Draft to Approved.
- **Q4.** After the switch, plan-only commits are pushed straight to `main`; branch protection lets the repo owner bypass the pull request rule for them.
- **Q5.** 0005 stays Draft, because it is being worked on now. 0006 becomes AI-Draft and is pushed that way: it was written to keep an idea and hasn't been reviewed in depth.
