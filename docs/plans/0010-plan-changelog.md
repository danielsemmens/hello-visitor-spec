# 0010 — A changelog in every plan

- **Repo:** hello-visitor-spec
- **Status:** AI-Draft
- **Date:** 2026-12-05
- **Commit message:** `0010-plan-changelog: docs(workflow): log every change made to a plan after approval`

> **Parked.** Daniel asked for this to wait until after the Go stack exists. Not to be worked on before then.

## Context

Plan 0009 changed twice after it had been approved: once when writing it showed the endpoint list needed `/api/info`, and again after an independent review before the first commit (full paths, request length checks, `lang` tags, telemetry off). Each time the plan went back to Draft and Daniel re-approved it, as `docs/WORKFLOW.md` requires. But the plan file only shows its final text: nothing in it says what changed after approval, when, or why. The conversation held that record, and conversations aren't kept.

## Goal

Every plan has a Changelog section. Any change to a plan after it is first approved adds an entry saying what changed, why, and when, so the plan itself shows how it evolved and a reader can tell what the original approval covered.

## Concepts

- **Decisions vs. Changelog.** Decisions record answers to open questions, before approval. The changelog records changes to the agreed plan after approval. Keeping them apart shows which parts were settled up front and which were changed later.
- **Why not rely on git history.** `git log -p` shows every edit, but only as diffs with no reason, and plans changed before their first commit (as 0009 was) have no history at all. A short entry in the plan carries the reason and survives a squash merge.
- **Relation to plan 0006.** The open workflow spec (0006) will need the same idea; this plan tries it here first.

## Scope

- `docs/plans/TEMPLATE.md`: a `## Changelog` section after Decisions, with the entry format.
- `docs/WORKFLOW.md`: in "If an Approved plan has to change", every such change adds a Changelog entry.
- Plan 0009: backfill entries for its changes after approval.

## Out of scope

- Backfilling plans other than 0009.
- Changing the rule that an Approved plan that changes goes back to Draft.

## Acceptance criteria

1. `TEMPLATE.md` has a Changelog section after Decisions, with the entry format.
2. `WORKFLOW.md` requires an entry for every change to a plan after its first approval.
3. Plan 0009 has entries for its changes after approval.
4. The commit touches only `TEMPLATE.md`, `WORKFLOW.md`, plan 0009 and this plan, and this plan is marked Done in it.
5. The commit message is exactly the one in this plan's header.

## Steps

1. Daniel reviews the plan, answers the open questions and approves it.
2. Claude makes the changes.
3. Daniel reviews, marks this plan Done, commits and pushes.

## Open questions

**Q1. Entry format?** *Recommendation:* one bullet per change: `- **YYYY-MM-DD:** what changed (sections) — why. Re-approved: yes/pending.`

**Q2. Does a logged change still send the plan back to Draft?** *Recommendation:* yes, keep the current rule; the changelog records changes, it doesn't replace re-approval. An option for later: allow typo-level fixes without re-approval, as long as they're logged.

**Q3. Does it start when the plan is first approved, or when its status first leaves AI-Draft?** *Recommendation:* first approval. Before that, the plan is still being shaped, and Decisions already records the answers.
