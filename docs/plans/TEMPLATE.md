# NNNN — Title

- **Repo:** <repo name>
- **Status:** AI-Draft | Draft | Approved | Done | Abandoned
- **Date:** YYYY-MM-DD
- **Commit message:** `NNNN-slug: type(scope): summary`
- **Reason abandoned:** <only when Status is Abandoned: why, and what replaces it, if anything; delete this line otherwise>

<!--

How to fill in the header. The full working agreement is in docs/WORKFLOW.md.

Statuses:
- AI-Draft: written by Claude, not yet reviewed by Daniel. May be pushed in a plan-only commit. Every new plan starts here.
- Draft: reviewed by Daniel (who sets it), still under discussion.
- Approved: set only by Daniel, by editing this file. Claude implements nothing until the file says Approved.
- Done: set by Daniel, in the same commit that implements the plan.
- Abandoned: set by Daniel, with the reason recorded in "Reason abandoned".

Commit messages:
- Implementation commit: `NNNN-slug: type(scope): summary`. The type is a Conventional Commits type (feat, fix, docs, test, ci, refactor, chore). The plan is marked Done in this commit.
- Plan-only commit (adding or updating plan docs in any status, possibly several at once): `plan(<scope>): <verb> NNNN-slug[, NNNN-slug…]`, with no number prefix; the verb is `add`, `update` or `abandon`, e.g. `plan(api): add 0003-visits, 0004-stats`.
- No `Co-Authored-By: Claude` line (see docs/WORKFLOW.md).

-->

## Context

Why this commit, and what came before it.

## Goal

One or two sentences: what is true after this commit that wasn't before.

## Concepts

What needs to be understood to review this change: the ideas, the trade-offs, and why this approach was chosen over the alternatives.

## Scope

What this commit includes.

## Out of scope

What it deliberately leaves for later.

## Acceptance criteria

Concrete, checkable statements. The commit is done only when every one is true.

1. …

## Steps

1. …

## Open questions

Anything still undecided, and who decides.
