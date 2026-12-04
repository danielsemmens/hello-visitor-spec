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
- **Conversation logs and ratings.** Behind each implementation report sits the conversation itself. A **conversation log** keeps it, so a reader can check the report against what was actually said, and a **rating** scores how effective the collaboration was: conversations where questions were asked, assumptions were challenged (in both directions) and decisions changed because of the discussion score high; plan → approve → approve with no discussion scores low; mistakes and rework (such as an agent breaking a rule) count against. Together they are the evidence for the claim behind this spec: that working with an AI agent is closer to a tech lead's skill set than a developer's. Two risks shape the design: raw transcripts contain things that must never be published (personal details, file paths, secrets in tool output), so logs are curated and redacted and the approver reviews them before they're committed; and an agent rating its own work is biased, so the agent proposes a rating with evidence against a fixed rubric and the approver sets the final score.
- **History vs. current state (the main risk).** Plans and reports are point-in-time records: they describe changes, not the product as it is now. To answer "how does X work today?" from history alone, an agent has to replay every change, and older plans may contradict newer ones. So the record also needs **current-state documents** that are updated by the plans that change them, like `SPEC.md` here, and, where possible, **executable specifications** that can't drift because tests run them, like Hello, Visitor's conformance suite. The spec should say that a plan that changes behaviour updates the current-state document in the same commit. This is the classic "living documentation" problem; the difference AI makes is in reading and connecting the record, not in keeping it true.
- **Why the human gates exist: from developer to tech lead.** When someone else writes the code, the person responsible for it has to make a focused, deliberate effort to understand it and own it; reading a change is not the same as having written it. Working with an AI agent moves a developer from writing code to something closer to a tech lead leading junior-to-mid-level developers: setting direction, briefing, asking and answering questions, reviewing, and deciding what ships. The skill set shifts, so the steps shift (written plans, explicit approval, review before commit, verification after push) and so do the obligations (the human answers for every line, whoever typed it). The limits on what the agent may do on its own and the required human approvals are how the workflow builds that ownership in, rather than leaving it to good intentions. The analogy has limits that make the gates more necessary, not less: an agent is fast and sounds equally confident when it is wrong, doesn't carry lessons from one session to the next unless they're written down, and challenges the plan only when asked to. The spec's README opens with this rationale.
- **Spec vs. adoption. The spec defines roles, document types and rules. A project adopts a version of it and records its own choices: who the approvers are, which agent it uses, its statuses, whether the agent may run git. This is the same split as Hello, Visitor's contract (`SPEC.md`) and each stack's implementation.
- **Roles, not names.** The spec speaks of the *approver* (a human who can open the gate) and the *agent* (the AI that drafts and implements). A project maps roles to people and tools.
- **Configurable statuses, fixed meanings.** Each project chooses its own status names and how many it has, declared in the Status row of its templates (for example `AI-Draft | Draft | Approved | Done | Abandoned` for plans). What can't be configured away is the approval gate: the project must say which plan status opens it, and the agent implements only plans in that status. Tickets have their own statuses, declared the same way in the ticket template.
- **Tickets without a ticketing system.** Tickets live in the repo, one file per ticket from `docs/tickets/TEMPLATE.md`, with a status and a fixed set of fields, so an agent can reliably filter, find, de-duplicate and summarize them ("what's open in the API area?", "is this already ticketed?").
- **Tickets with a ticketing system.** The tracker holds the tickets; plans link to them with an optional `Ticket:` header field, and the repo has no ticket files. There is only ever one source of truth: tickets are never mirrored between the repo and a tracker, because two copies always drift.
- **Ticket → plan.** When work starts on a ticket, a plan is written that links to it, and the ticket's status moves on. Open questions and out-of-scope items a plan defers become new tickets rather than being lost when the plan is Done.
- **Agent-neutral core, agent-specific adapters.** The spec is plain Markdown any agent can follow, and adoption goes in `AGENTS.md`, a cross-tool convention for instructions to AI coding agents. Adapters for a particular agent are optional: for Claude Code, a `CLAUDE.md` snippet, permission settings, and a hook that blocks edits when no plan is in the gate-opening status.
- **Agent permissions, in three layers.** The approval gate is only trustworthy if the agent can look but not change on its own, so permissions are part of the core spec, not an adapter detail. (1) **Policy** in the core spec, agent-neutral, as capability levels: *read* (inspect files, history, remote state), *narrow changes* (named exceptions with conditions, such as creating an approved plan's branch) and *human only* (staging, committing, pushing, merging, rewriting history, anything that can destroy work). The spec requires enforcement wherever the agent supports it. (2) **Project choices** in `AGENTS.md`, next to the gate status and the approvers, e.g. "agent may create plan branches: yes; agent may push: no". (3) **Enforcement** in each agent's adapter: for Claude Code, a `settings.json` with allow and deny rules that projects commit as `.claude/settings.json`, so the enforcement is public and travels with the repo. Hello, Visitor's interim settings from plan 0005 are replaced by this.
- **Adopting the spec: the setup is the first plan.** A project adopts the spec by copying `ADOPT.md` into its repo (or pointing the agent at its pinned URL) and telling the agent: "Read ADOPT.md and follow it." Three things shape what happens next. (1) **Reading once isn't enough.** An agent follows instructions only while they're in its context, so the setup must write the project's rules into the file the agent loads at the start of every session (`AGENTS.md`, plus a one-line pointer in `CLAUDE.md` for Claude Code); that file, not `ADOPT.md`, carries the rules from then on. (2) **The setup goes through the gate.** The agent asks the human a few questions (ticket system or not, approvers, statuses, which agent, branch policy), then writes an AI-Draft plan `0001-adopt-<spec name>` listing every file and folder it will create, and creates nothing until the human approves it. The project's first change demonstrates the whole cycle on something harmless, and the adoption is on record like everything else. (3) **The agent doesn't set its own limits unreviewed.** The permission settings are created by that approved plan, so the human reviews them first, and they include rules that deny the agent edits to the settings themselves and to `AGENTS.md`/`CLAUDE.md`. From then on only a human changes the agent's rules. (Hello, Visitor learned this the hard way: its agent wrote its own permission file, and nothing technical stopped it from loosening it.)
- **Reporting from the record.** Tickets, plans and their statuses are structured enough to produce reports on demand: a status report, a changelog (Done plans in commit order), a product overview from the current-state documents. The spec defines the fields reports rely on, not the reports' format.
- **Prior art.** Architecture Decision Records (ADRs) record decisions but not the requirements or the work. RFC processes (Rust, Python PEPs) gate designs but not individual commits. "Docs as code" keeps documentation in the repo but doesn't tie it to each change. Behaviour-driven development (Gherkin) makes requirements executable but covers only behaviour. Spec-driven AI tools (GitHub Spec Kit, Kiro) generate specs and tasks for an agent but don't make human approval of the written plan a hard gate or keep the conversation. This spec's distinctive features are the whole linked record (ticket, plan, report, commit), the file-edited approval gate, and acceptance criteria verified after the push. The spec's README compares itself with these honestly.

## Scope

When this plan is implemented:

- **The new spec repo** (bootstrapped by its own `0001` plan, which carries over this plan's decisions):
  - `SPEC.md`: the problem statement; roles; document types (ticket, plan, implementation report, conversation log, current-state document); the rating rubric; the cycle; the approval gate; agent permissions (capability levels and the enforcement requirement); configurable statuses and the gate-opening status; plan and ticket structure; commit message formats; tickets with and without a ticketing system; reporting fields; versioning;
  - `ADOPT.md`: the setup instructions an agent follows: the questions to ask, the `0001-adopt-…` plan to write, and the files to create once it is approved;
  - `templates/`: plan template, ticket template, implementation report template (including the rating), conversation log format, an `AGENTS.md` adoption snippet;
  - `adapters/claude-code/`: a `CLAUDE.md` snippet, a `settings.json` that enforces the permission policy (to be committed by projects as `.claude/settings.json`) and denies the agent edits to its own settings, `AGENTS.md` and `CLAUDE.md` and, if its plan approves it, the approval-gate hook;
  - `README.md`: a "Getting started" section (copy `ADOPT.md`, tell the agent to read and follow it, answer its questions, approve the `0001-adopt-…` plan, commit); why the workflow exists (code as the de facto product documentation) and why it limits the agent and requires human approval (the shift from developer to tech lead, and the ownership it demands), the comparison to prior art, and a license.
- **This repo:**
  - `docs/WORKFLOW.md` becomes "This project follows <spec name> v0.1" plus Hello, Visitor's choices: Daniel is the only approver, Claude is the agent, the plan and ticket statuses and which one opens the gate, which git and gh commands Claude may run, branch rules, no AI co-author trailer, no hard line breaks in prose;
  - `docs/plans/TEMPLATE.md` is replaced by the spec's plan template (with the optional ticket field);
  - `docs/tickets/TEMPLATE.md` and the first tickets, seeded with the ideas currently parked in the roadmap and in conversation;
  - `docs/reports/` and `docs/conversations/` (or the chosen layout, Q11) for implementation reports with ratings and conversation logs, from this plan on;
  - `AGENTS.md` records the adoption, including which narrow changes the agent may make;
  - `.claude/settings.json`, committed, from the Claude Code adapter; it replaces the interim settings in the Code folder from plan 0005.
- `CLAUDE.md` in the Code folder (outside the repos) points at the spec instead of repeating it.

## Out of scope

- Tool integrations that sync with Jira, Linear or GitHub Issues. Plans only link to tickets.
- Generating reports automatically (on every push, for example); v0.1 produces them on request.
- Adapters for agents other than Claude Code. The core spec stays agent-neutral so others can add them.
- Rewriting earlier Hello, Visitor plans to the new template. (Backfilling reports, logs and ratings for earlier plans is Q13.)

## Acceptance criteria

1. The new spec repo is public, licensed, and its `SPEC.md` uses roles (approver, agent) and contains no project names or personal names.
2. The spec states the problem it addresses (code as the de facto product documentation) and defines the four document types and how they link to each other and to commits.
3. The spec defines the approval gate: only an approver opens it, by editing the plan file, and the agent doesn't implement a plan unless it is in the project's gate-opening status.
4. Plan and ticket statuses are configurable through their templates' Status rows, and the spec requires each project to name its gate-opening plan status.
5. The spec defines tickets for projects without a ticketing system (one file per ticket from a template, with a status and fixed fields an agent can filter on) and a `Ticket:` plan header field for projects with one, with the rule that tickets are never kept in both places.
6. The spec defines agent permissions as capability levels (read, narrow changes, human only), requires each project to state its narrow changes in `AGENTS.md`, and requires enforcement where the agent supports it; the Claude Code adapter includes settings that enforce it.
7. The spec repo's README explains why the agent's actions are limited and human approval is required: the shift from developer to something closer to a tech lead, and the focused effort it takes to understand and own changes someone else wrote.
8. The spec defines conversation logs (curated, redacted, reviewed by the approver before commit) and a rating rubric, with the agent proposing a rating with evidence and the approver setting the final score.
9. `ADOPT.md` makes the agent ask the setup questions, write an AI-Draft `0001-adopt-…` plan listing every file it will create, and create nothing until that plan is Approved; the rules end up in `AGENTS.md` (and a `CLAUDE.md` pointer), and the Claude Code adapter's settings deny the agent edits to its own settings, `AGENTS.md` and `CLAUDE.md`.
10. The spec defines how deferred open questions and out-of-scope items become tickets, and that a plan that changes behaviour updates the affected current-state document in the same commit.
11. This repo's `WORKFLOW.md` names the spec version it follows and contains only project-specific choices; nothing in it repeats the spec.
12. This repo has `docs/tickets/TEMPLATE.md` and tickets for the ideas currently parked in the roadmap and in conversation.
13. The commit in this repo touches only `docs/WORKFLOW.md`, `docs/plans/TEMPLATE.md`, `docs/tickets/`, the report and conversation folders, `AGENTS.md`, `.claude/settings.json`, `docs/ROADMAP.md` (to move parked ideas into tickets) and this plan, and this plan is marked Done in it.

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

**Q7. Implementation reports and ratings in v0.1?** *Recommendation:* yes, both, as Daniel wants them part of the system from the start. One report per plan, with a short template: summary; questions asked; assumptions challenged; decisions that changed because of the discussion; mistakes and rework; links to the plan, commit and conversation log; and the rating (Q12).

**Q8. Agent-neutral or Claude-specific?** *Recommendation:* agent-neutral core with adoption in `AGENTS.md`, plus an optional Claude Code adapter. It reaches more projects, and the core rules don't depend on any one tool.

**Q9. Name.** The spec needs a short, searchable name for its repo and for "This project follows …". *Recommendation:* decide when this plan is revisited, now that its scope is product documentation and not only a workflow; candidates to start from: "Plan Gate", "Living Record", "Product Record".

**Q10. License.** *Recommendation:* MIT, matching Hello, Visitor. It is permissive and familiar; a documents-only license (CC BY 4.0) would complicate reuse once the repo holds scripts like the hook.

**Q11. What goes in a conversation log, and where?** Options: (a) the raw transcript as the agent recorded it; (b) a curated transcript: the human's and agent's messages in full, tool calls reduced to one line each ("read `SPEC.md`", "ran the unwrap check"), personal details and secrets redacted; (c) no log, the report only. *Recommendation:* (b), one Markdown file per plan in `docs/conversations/NNNN-slug.md`, next to `docs/reports/NNNN-slug.md`. Raw transcripts are large, full of tool output nobody reads, and risky to publish; (c) leaves the report unverifiable. The agent produces the curated log, and the approver reviews it before it's committed, like any other file.

**Q12. How are ratings made?** *Recommendation:* a fixed rubric scored 1–5 per criterion: questions asked; assumptions challenged (by either side); decisions changed by the discussion; explanation (did the human end up understanding the change well enough to defend it); mistakes and rework (scored inversely). The agent proposes scores with a quoted example for each; the approver sets the final scores, the same way he sets plan statuses. Scores are per plan, never averaged into a single headline number without the per-criterion detail.

**Q13. Backfill earlier plans?** Claude Code keeps session transcripts locally, so the conversations behind plans 0001–0006 may still exist. *Recommendation:* yes, backfill reports, logs and ratings for every plan whose transcript still exists, as a separate plan right after this one; the early conversations (the spec review, the trailer decision, the approval-gate catch on 0004) are among the most instructive.

**Q14. How does a project set up the spec?** Options: (a) AI-led: copy `ADOPT.md`, tell the agent to follow it; the agent asks questions and writes an `0001-adopt-…` plan for approval; (b) a setup script (`init.sh`, or a package run with `npx`): repeatable, but rigid, can't ask questions or adapt to an existing repo, and asks users to run someone else's script; (c) an agent-specific plugin (for example a Claude Code `/adopt` command): smooth, but ties the core to one agent. *Recommendation:* (a) as the documented way, because it fits the spec's own argument (the AI does the work, the human approves it) and works with any agent; (c) can come later as part of an adapter.

**Q15. How does Hello, Visitor adopt the spec?** It already follows most of it. *Recommendation:* Hello, Visitor adopts through `ADOPT.md` too, as the spec's first real test: the agent writes its `0001-adopt-…` plan, which in this repo is numbered as the next plan, and the gaps it finds feed back into the spec before v0.1 is tagged.
