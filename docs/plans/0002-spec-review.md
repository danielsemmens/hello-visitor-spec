# 0002 — Review and adopt spec v0.1

- **Repo:** hello-visitor-spec
- **Status:** Done
- **Date:** 2026-12-02
- **Commit message:** `0002-spec-review: docs(spec): adopt spec v0.1 and extend plan template`

## Context

`SPEC.md` was drafted before the working agreement existed and has never been reviewed. Since then several decisions changed what it should say: the hub lives at `/sandbox/developer`, cross-stack totals come from an integration layer rather than the browser, and the plan conventions grew (plan-only commits, more statuses). The spec is the contract every backend is built and tested against, so it needs a real review before any backend code is written.

## Goal

`SPEC.md` v0.1.0 is reviewed, every open question below has a recorded decision, and the spec is committed as the contract Phase 2 builds against. The plan template reflects the conventions agreed so far.

## Concepts

- **Contract-first design.** The spec and `openapi.yaml` (written in a later plan) are the source of truth; implementations follow them, not the other way round. Changing behaviour means changing the spec first.
- **Backend contract vs. site features.** The backend contract only covers what one stack does on its own. Combining stats across stacks belongs to the site's integration layer, so no backend ever needs to know other stacks exist.
- **RFC 9457 problem details.** A standard JSON shape for HTTP errors. Its `type` field is a URI that should lead a human to documentation about that error.
- **Escape on output, not on input.** User text is stored as given and escaped by whatever displays it, because the right escaping depends on where it goes (HTML, JSON, logs, CSV). Escaping on input mangles data and only protects one place. This is what stops cross-site scripting (XSS).
- **Parameterized queries.** The query and its values go to the database separately, so a value can never change the query's structure. This prevents SQL injection; escaping only tries to.
- **Semantic versioning for a contract.** Major = breaking change for clients, minor = new optional capability, patch = clarification. Pre-1.0 (`0.x`) signals the contract may still change.

## Scope

- `SPEC.md`: apply the decisions below; update all paths to `/sandbox/developer`; rewrite the cross-stack totals section to describe the integration layer and remove it from the backend contract; move endpoints under `/api/v1`; add an injection section (Q10).
- `docs/plans/TEMPLATE.md`:
  - statuses `Draft | Approved | Done | Abandoned`, with a "Reason abandoned" field;
  - both commit message formats: implementation commits (`NNNN-slug: type(scope): summary`, plan marked Done in the same commit) and plan-only commits (`plan(subject): plan names`, no number).
- `README.md`: link to `SPEC.md` and to the new workflow doc.
- `docs/WORKFLOW.md` (new): the working agreement in one place:
  - the cycle: plan → approve → code → approve → commit → push;
  - **the approval gate:** Claude writes plans as Draft; only Daniel changes a plan's status to Approved, by editing the file himself, and Claude reads the file and must see Approved before implementing anything. Approval given in chat doesn't count. Daniel also sets Done and Abandoned;
  - what each status means and who sets it;
  - both commit message formats;
  - Daniel runs all git and gh commands;
  - formatting: no hard line breaks in prose.
- **Prose formatting:** remove hard line breaks inside paragraphs and list items in every Markdown file (`SPEC.md`, `docs/ROADMAP.md`, `docs/plans/*.md`), so text soft-wraps to the window. Code blocks and tables keep their line breaks.
- **Plan headers:** turn the header fields (Repo, Status, Date, Commit message) into a bulleted list in `TEMPLATE.md`, `0001` and this plan. As plain lines, GitHub joins them into one run-on line.
- This plan, marked Done in the same commit.

## Out of scope

- `openapi.yaml`, `i18n/`, `moderation/` and `conformance/` (separate plans).
- The integration layer itself (Phase 4, `danielsemmens.com` repo).

## Acceptance criteria

1. `SPEC.md` is version `0.1.0` and says it has been reviewed.
2. Every question under "Open questions" has a decision recorded in a Decisions section of this plan, and `SPEC.md` matches each decision.
3. No path in `SPEC.md` uses `/sandbox/` without `/developer`.
4. `SPEC.md` describes cross-stack totals as the site integration layer's job; the backend contract contains only per-stack `GET /api/stats`.
5. `TEMPLATE.md` lists the four statuses, has a "Reason abandoned" field, and documents both commit message formats.
6. `README.md` links to `SPEC.md` and `docs/WORKFLOW.md`.
7. `docs/WORKFLOW.md` states the approval gate: only Daniel sets Approved by editing the plan file, and Claude does not implement a plan whose file doesn't say Approved.
8. No Markdown file in the repo has a hard line break inside a paragraph or list item. Each file's wording is otherwise unchanged by the reformatting; checked by comparing its word sequence before and after.
9. Plan header fields show on separate lines when viewed on GitHub.
10. The commit touches only `SPEC.md`, `README.md`, `docs/WORKFLOW.md`, `docs/ROADMAP.md`, `docs/plans/TEMPLATE.md`, `docs/plans/0001-bootstrap.md` and this plan, and this plan is marked Done in it.
11. The commit message is exactly the one in this plan's header, followed by the `Co-Authored-By: Claude` line.

## Steps

1. Daniel answers the open questions (Claude gives a recommendation for each).
2. Record the decisions in this plan.
3. Daniel sets this plan's status to Approved in the file.
4. Claude revises `SPEC.md`, `TEMPLATE.md` and `README.md`, writes `docs/WORKFLOW.md`, then unwraps every Markdown file with a script that refuses to write if the word sequence changes.
5. Daniel reviews and approves the changes.
6. Daniel marks this plan Done, commits and pushes.

## Open questions

Each has a recommendation; Daniel decides.

**Q1. What counts as a visit?** The draft counts every page load, so refreshing inflates the numbers. *Recommendation:* a repeat load by the same visitor ID on the same stack within 30 minutes returns the existing visit instead of creating a new one (the response says which happened).

**Q2. "Same name" — visits or people?** The draft counts visits with that name. "Visitors with the same name" sounds like people. *Recommendation:* count distinct visitor IDs with that name.

**Q3. What appears in the visit log?** *Recommendation:* only visits that have a name, since anonymous rows ("visitor, 2 min ago") add noise. The page warns that a name and message will be shown publicly before they're sent.

**Q4. The word blocklist in a public repo.** A plain-text list means the repo publishes a list of slurs. Options: (a) commit our own list; (b) reference a well-known open list by URL and pin its version, fetched at build time; (c) store only hashes of the words. *Recommendation:* (b) — it's maintained by others, keeps the repo clean, and pinning keeps every stack identical.

**Q5. Where do problem `type` URIs point?** The draft uses `danielsemmens.com/sandbox/...problems/...`, which won't exist for months. *Recommendation:* point at anchors in `SPEC.md` on GitHub (e.g. `.../hello-visitor-spec/blob/main/SPEC.md#problem-validation`), which resolve today.

**Q6. Version the API in the URL?** Options: `/api/...` with the spec version in `/api/info` (as drafted), or `/api/v1/...`. *Recommendation:* keep `/api/...`. The frontend reads `specVersion` from each stack; a URL version only pays off when two versions must run side by side, which won't happen here.

**Q7. Languages.** Draft: `en`, `es`, `fr`, `de`, `pt`. *Recommendation:* keep; Spanish matters for Huertolandia, and five is enough to exercise fallback rules.

**Q8. Spoofable visitor IDs.** IDs come from the browser, so anyone can invent new ones and inflate "unique visitors". *Recommendation:* accept it for a demo, and say so in the spec. Rate limits cap the damage.

**Q9. Rate limits.** Draft: 30 visit records/min and 5 name/message updates/min per IP. *Recommendation:* keep as a starting point; revisit once there's real traffic.

**Q10. Script injection and other injection attacks.** Names and messages are user text shown to other visitors, so the spec must say how stacks and the frontend keep that text from running as code. *Recommendation:* escape on output, not on input; keep storage access parameterized; five rules, recorded under Decisions.

## Decisions

- **Q1.** A repeat `POST /api/v1/visits` by the same visitor ID on the same stack within 30 minutes of that visitor's latest visit returns the existing visit with `200`; a new visit returns `201`.
- **Q2.** "Same name" counts distinct visitor IDs whose visits on this stack have that normalized name. A visitor who used two names counts under both.
- **Q3.** The visit log shows only named visits. A message requires a name: a message without a name (in the request or already on the visit) is a validation error. The page warns before sending that the name and message will be public.
- **Q4.** The blocklist is an external open list (List of Dirty, Naughty, Obscene, and Otherwise Bad Words), referenced by URL at a pinned commit with a SHA-256 checksum, downloaded and verified at build time, with its license credited. `moderation/extra.txt` in this repo adds our own words, including the harmless test word `blockedtestword`, which the conformance suite uses; no real blocked word appears in this repo. The spec says the filter is a basic deterrent, not real moderation.
- **Q5.** Problem `type` URIs are `https://danielsemmens.com/sandbox/developer/problems/<slug>`. They are stable identifiers; until Phase 4 makes them resolve, `SPEC.md` documents each one under an explicit anchor (`<a id="problem-<slug>">`).
- **Q6.** Endpoints are versioned in the URL as `/api/v1/...` (`/health` stays unversioned). The `v1` path stays the same throughout spec `0.x`, even if the contract changes; `v2` appears only for a breaking change after 1.0. `specVersion` in `/api/v1/info` remains.
- **Q7.** Supported languages stay `en`, `es`, `fr`, `de`, `pt`.
- **Q8.** Visitor IDs are client-generated and accepted as spoofable. The spec states that counts are approximate and can be inflated, that rate limits cap the damage, and that visitor IDs are never returned in any response (a conformance test checks this).
- **Q9.** Rate limits stay at 30/min for `POST /api/v1/visits` and 5/min for `PATCH /api/v1/visits/{id}` per client IP. The client IP is the rightmost `X-Forwarded-For` entry added by the trusted proxy, with the number of trusted proxy hops set by configuration. How this works behind the Next.js integration layer is decided in Phase 4.
- **Q10.** `SPEC.md` gets an injection section with five rules:
  1. **Store and return text unchanged.** Backends store names and messages exactly as given (after trimming and normalization) and return them unchanged; escaping is the job of whatever displays the text. API responses use `Content-Type: application/json` and `X-Content-Type-Options: nosniff`. A conformance test stores `<script>alert(1)</script>` as a name and checks it comes back unchanged.
  2. **The frontend never inserts user text as HTML.** No `dangerouslySetInnerHTML`, enforced by a lint rule in the site repo.
  3. **Content Security Policy on the site** that allows only the site's own scripts, as a second line of defence. A note for Phase 4; not part of the backend contract.
  4. **Character rules.** Names and messages reject Unicode categories `Cc` (control) and `Cf` (format, including bidirectional overrides). Lengths are counted in Unicode code points after NFC normalization. Names and messages are never logged.
  5. **Parameterized storage access.** All storage access uses parameterized queries or the driver's typed query builders; user input is never joined into a query string (for MongoDB, filters are built from typed values, never from client JSON). Query structure (columns, sort order, tables) comes only from fixed allowlists in code. The pagination cursor is untrusted input: decoded, type-checked, and rejected with `400` if invalid. Each stack's database user can read and write only its own data and cannot drop or change it; schema changes run under a separate user at deploy time. The conformance suite sends injection strings as names, stats queries and cursors and expects them stored unchanged or rejected with `400`, never a `500` or wrong counts; each stack's CI also runs a static analyzer, named in that stack's plan.
