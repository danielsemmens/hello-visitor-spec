# 0006 — Extract the workflow into an open-source spec

- **Repo:** hello-visitor-spec (and a new spec repo, bootstrapped by its own plan)
- **Status:** AI-Draft
- **Date:** 2026-12-03
- **Commit message:** `0006-open-workflow-spec: docs(workflow): adopt the open workflow spec`

## Context

**The problem this addresses.** The software industry has never settled on a good way to document what a product is and how it should behave. Requirements documents drift out of date, wikis go stale, and tickets are closed and forgotten. In practice, the code becomes the main documentation of the product. That is a poor substitute: code is complicated, says *how* far more clearly than *what* or *why*, and is an inefficient way for anyone, technical or not, to learn what the product is supposed to do.

**The idea.** A repo that keeps tickets (what is wanted and why), plans (how each change is made, with the decisions and acceptance criteria) and reports on the implementation conversations (how the decisions were reached), next to the code they produced, is a rich record of what the product is, how it should behave and how it does it. The historical obstacle has been human limits: finding the relevant pieces, holding the details, and synthesizing hundreds of documents into an answer. AI changes that. An agent can search, read and summarize the whole record on demand, so a structured record becomes a working source of product documentation instead of an archive nobody reads.

**Where this starts.** `docs/WORKFLOW.md` describes how every change in this project is made: a written plan with acceptance criteria, an approval gate that only a human can open by editing the plan file, an AI agent that implements only approved plans, commit messages that link back to their plan, and a check of the pushed commit against the plan. Nothing in it is specific to Hello, Visitor. But it is written for one project and two named people, its rules are split between `WORKFLOW.md`, the plan template and a `CLAUDE.md` outside any repo, and there are no tickets: ideas that come up mid-conversation live in a roadmap section or in chat.

## Goal

The workflow is published as a versioned, open-source spec for keeping a product's tickets, plans, implementation reports and code together as its documentation. Any project can adopt it, with or without a ticketing system, and with any AI coding agent. Hello, Visitor becomes its first adopter: its `WORKFLOW.md` says which spec version it follows and lists only its project-specific choices.

## Concepts

- **The record as documentation.** Three kinds of document, each answering a different question: a **ticket** says what is wanted and why; a **plan** says how one change is made, what was decided and how to verify it; an **implementation report** says how the conversation went: what was asked, which assumptions were challenged, what changed as a result. Linked to each other and to the commits, they explain the product at every level from intent to code.
- **History vs. current state (the main risk).** Plans and reports are point-in-time records: they describe changes, not the product as it is now. To answer "how does X work today?" from history alone, an agent has to replay every change, and older plans may contradict newer ones. So the record also needs **current-state documents** that are updated by the plans that change them, like `SPEC.md` here, and, where possible, **executable specifications** that can't drift because tests run them, like Hello, Visitor's conformance suite. The spec should say that a plan that changes behaviour updates the current-state document in the same commit. This is the classic "living documentation" problem; the difference AI makes is in reading and connecting the record, not in keeping it true.
- **Spec vs. adoption.** The spec defines roles, document types and rules. A project adopts a version of it and records its own choices: who the approvers are, which agent it uses, its statuses, whether the agent may run git. This is the same split as Hello, Visitor's contract (`SPEC.md`) and each stack's implementation.
- **Roles, not names.** The spec speaks of the *approver* (a human who can open the gate) and the *agent* (the AI that drafts and implements). A project maps roles to people and tools.
- **Configurable statuses, fixed meanings.** Each project chooses its own status names and how many it has, declared in the Status row of its templates (for example `AI-Draft | Draft | Approved | Done | Abandoned` for plans). What can't be configured away is the approval gate: the project must say which plan status opens it, and the agent implements only plans in that status. Tickets have their own statuses, declared the same way in the ticket template.
- **Tickets without a ticketing system.** Tickets live in the repo, one file per ticket from `docs/tickets/TEMPLATE.md`, with a status and a fixed set of fields, so an agent can reliably filter, find, de-duplicate and summarize them ("what's open in the API area?", "is this already ticketed?").
- **Tickets with a ticketing system.** The tracker holds the tickets; plans link to them with an optional `Ticket:` header field, and the repo has no ticket files. There is only ever one source of truth: tickets are never mirrored between the repo and a tracker, because two copies always drift.
- **Ticket → plan.** When work starts on a ticket, a plan is written that links to it, and the ticket's status moves on. Open questions and out-of-scope items a plan defers become new tickets rather than being lost when the plan is Done.
- **Agent-neutral core, agent-specific adapters.** The spec is plain Markdown any agent can follow, and adoption goes in `AGENTS.md`, a cross-tool convention for instructions to AI coding agents. Adapters for a particular agent are optional: for Claude Code, a `CLAUDE.md` snippet, permission settings, and a hook that blocks edits when no plan is in the gate-opening status.
- **Reporting from the record.** Tickets, plans and their statuses are structured enough to produce reports on demand: a status report, a changelog (Done plans in commit order), a product overview from the current-state documents. The spec defines the fields reports rely on, not the reports' format.
- **Prior art.** Architecture Decision Records (ADRs) record decisions but not the requirements or the work. RFC processes (Rust, Python PEPs) gate designs but not individual commits. "Docs as code" keeps documentation in the repo but doesn't tie it to each change. Behaviour-driven development (Gherkin) makes requirements executable but covers only behaviour. Spec-driven AI tools (GitHub Spec Kit, Kiro) generate specs and tasks for an agent but don't make human approval of the written plan a hard gate or keep the conversation. This spec's distinctive features are the whole linked record (ticket, plan, report, commit), the file-edited approval gate, and acceptance criteria verified after the push. The spec's README compares itself with these honestly.

## Scope

When this plan is implemented:

- **The new spec repo** (bootstrapped by its own `0001` plan, which carries over this plan's decisions):
  - `SPEC.md`: the problem statement; roles; document types (ticket, plan, implementation report, current-state document); the cycle; the approval gate; configurable statuses and the gate-opening status; plan and ticket structure; commit message formats; tickets with and without a ticketing system; reporting fields; versioning;
  - `templates/`: plan template, ticket template, implementation report template, an `AGENTS.md` adoption snippet;
  - `adapters/claude-code/`: a `CLAUDE.md` snippet, permission settings and, if its plan approves it, the approval-gate hook;
  - `README.md` with the comparison to prior art, and a license.
- **This repo:**
  - `docs/WORKFLOW.md` becomes "This project follows <spec name> v0.1" plus Hello, Visitor's choices: Daniel is the only approver, Claude is the agent, the plan and ticket statuses and which one opens the gate, which git and gh commands Claude may run, branch rules, no AI co-author trailer, no hard line breaks in prose;
  - `docs/plans/TEMPLATE.md` is replaced by the spec's plan template (with the optional ticket field);
  - `docs/tickets/TEMPLATE.md` and the first tickets, seeded with the ideas currently parked in the roadmap and in conversation;
  - `AGENTS.md` records the adoption.
- `CLAUDE.md` in the Code folder (outside the repos) points at the spec instead of repeating it.

## Out of scope

- Tool integrations that sync with Jira, Linear or GitHub Issues. Plans only link to tickets.
- Generating reports automatically (on every push, for example); v0.1 produces them on request.
- Adapters for agents other than Claude Code. The core spec stays agent-neutral so others can add them.
- Rewriting earlier Hello, Visitor plans to the new template, or writing implementation reports for them retroactively.

## Acceptance criteria

1. The new spec repo is public, licensed, and its `SPEC.md` uses roles (approver, agent) and contains no project names or personal names.
2. The spec states the problem it addresses (code as the de facto product documentation) and defines the four document types and how they link to each other and to commits.
3. The spec defines the approval gate: only an approver opens it, by editing the plan file, and the agent doesn't implement a plan unless it is in the project's gate-opening status.
4. Plan and ticket statuses are configurable through their templates' Status rows, and the spec requires each project to name its gate-opening plan status.
5. The spec defines tickets for projects without a ticketing system (one file per ticket from a template, with a status and fixed fields an agent can filter on) and a `Ticket:` plan header field for projects with one, with the rule that tickets are never kept in both places.
6. The spec defines how deferred open questions and out-of-scope items become tickets, and that a plan that changes behaviour updates the affected current-state document in the same commit.
7. This repo's `WORKFLOW.md` names the spec version it follows and contains only project-specific choices; nothing in it repeats the spec.
8. This repo has `docs/tickets/TEMPLATE.md` and tickets for the ideas currently parked in the roadmap and in conversation.
9. The commit in this repo touches only `docs/WORKFLOW.md`, `docs/plans/TEMPLATE.md`, `docs/tickets/`, `AGENTS.md`, `docs/ROADMAP.md` (to move parked ideas into tickets) and this plan, and this plan is marked Done in it.

## Steps

1. Daniel answers the open questions (Claude recommends an option for each).
2. Hello, Visitor finishes Phase 1, so the spec draws on more than a handful of commits (see Q1).
3. Daniel sets this plan's status to Approved.
4. Claude drafts the new repo's `0001` bootstrap plan from this plan's decisions; it goes through its own cycle.
5. Once the spec repo has a tagged v0.1, Claude makes this repo's changes.
6. Daniel reviews and approves, marks this plan Done, commits and pushes.

## Open questions

Each has a recommendation; Daniel decides.

**Q1. When to implement?** The workflow has only been used for a few commits on one project. *Recommendation:* keep this plan unapproved until Phase 1 of Hello, Visitor is done, then revisit the decisions with that experience.

**Q2. Where do the plans for the new spec live?** Plans live in the repo they change, and the new repo doesn't exist yet. *Recommendation:* this plan stays here, because it changes this repo; the new repo starts with its own `0001` bootstrap plan that copies these decisions and links back to this plan.

**Q3. Ticket storage without a ticketing system.** Options: (a) one `docs/BACKLOG.md` file, one heading per ticket; (b) one file per ticket in `docs/tickets/`, from a template; (c) a section inside each plan. *Recommendation:* (b). Earlier this plan recommended (a), but now that tickets have their own template and status, one file per ticket fits better: each has a stable number to link to, status changes show clearly in history, and an agent can filter on the header fields. (c) loses tickets: they span plans, and a Done plan is no longer read.

**Q4. With a ticketing system.** *Recommendation:* an optional `Ticket:` field in the plan header holding the ticket URL; the tracker is the only place tickets live; the repo has no `docs/tickets/`. Commit messages keep the plan prefix, and the plan links to the ticket.

**Q5. How are configurable statuses declared?** Options: (a) only the template's Status row, with the gate-opening status named in `AGENTS.md`; (b) the Status row with the gate-opening status marked in it (e.g. `Approved (gate)`); (c) a separate configuration file. *Recommendation:* (a). The Status row is where people already look, as you suggested, and naming the gate status in `AGENTS.md` puts it in the file agents read first.

**Q6. Default ticket statuses.** *Recommendation:* `Open | Planned | Done | Won't do`, where Planned means a plan links to it, and Won't do records the reason like an abandoned plan.

**Q7. Implementation reports in v0.1?** *Recommendation:* yes, as a document type with a short template (summary; questions asked; assumptions challenged; decisions that changed because of the discussion; links to the plan and commit), one per plan. The effectiveness rating from the roadmap's AI collaboration record comes later, once there are reports to rate.

**Q8. Agent-neutral or Claude-specific?** *Recommendation:* agent-neutral core with adoption in `AGENTS.md`, plus an optional Claude Code adapter. It reaches more projects, and the core rules don't depend on any one tool.

**Q9. Name.** The spec needs a short, searchable name for its repo and for "This project follows …". *Recommendation:* decide when this plan is revisited, now that its scope is product documentation and not only a workflow; candidates to start from: "Plan Gate", "Living Record", "Product Record".

**Q10. License.** *Recommendation:* MIT, matching Hello, Visitor. It is permissive and familiar; a documents-only license (CC BY 4.0) would complicate reuse once the repo holds scripts like the hook.
