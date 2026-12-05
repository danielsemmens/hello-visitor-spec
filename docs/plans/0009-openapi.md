# 0009 — The HTTP contract: openapi.yaml

- **Repo:** hello-visitor-spec
- **Status:** Done
- **Date:** 2026-12-05
- **Commit message:** `0009-openapi: feat(api): add the openapi.yaml contract for spec v0.2`

## Context

`SPEC.md` v0.1.0 (plan 0002) describes what every backend must do, and says that the full detail of each endpoint, "including schemas, is in `openapi.yaml`". That file doesn't exist yet. Everything after it depends on it: the conformance suite (`conformance/`) tests backends against it, every stack implements it, and the shared frontend is written against it. It is the first Phase 1 deliverable after the spec itself.

Writing it also forces decisions the spec leaves open, because a machine-readable contract can't be vague: the exact shape of every request and response, the format of a visit ID, what happens to fields a client sends that the contract doesn't know.

## Goal

`openapi.yaml` describes every endpoint in `SPEC.md` completely enough that a backend can be built and tested from it alone: paths, parameters, request bodies, every response including errors, headers, schemas and examples. It agrees with `SPEC.md`, and a linter checks it on every push.

## Concepts

- **OpenAPI.** A standard, machine-readable format (YAML or JSON) for describing an HTTP API: its paths, operations, parameters, request and response bodies, and headers. Tools read it to render documentation, validate requests and responses, generate client and server code, and run mock servers. Here its main users are the conformance suite and the people building each stack.
- **Contract-first, again.** `SPEC.md` says *what* and *why* in prose; `openapi.yaml` says *exactly what goes over the wire*. Where the prose and the contract disagree, it's a bug in one of them, and both are fixed in the same commit. Rules a schema can't express (Unicode normalization, rate limits, the 30-minute visit window) stay in `SPEC.md`, and the contract points to them in descriptions.
- **OpenAPI 3.1 and JSON Schema.** Version 3.1 uses standard JSON Schema (2020-12) for its schemas; 3.0 used a near-copy with its own quirks (for example `nullable: true` instead of `type: [string, "null"]`). 3.1 is the current version and well supported by tooling, so a validator or code generator in any stack's language reads the same schema language. One detail matters here: JSON Schema's `maxLength` counts Unicode code points, which is exactly what the spec's length rules say.
- **Reusable components.** Schemas (`Visit`, `Stats`, `Problem`…), parameters and responses are defined once under `components` and referenced with `$ref`. Every error response, for instance, points to one `Problem` schema, so the RFC 9457 shape can't drift between endpoints.
- **Strict request schemas.** `additionalProperties: false` makes a schema reject fields it doesn't define. That turns a client's typo (`vistorId`) into a clear `400` instead of a silently ignored field, and makes every stack behave the same way, which the conformance suite can then test. The cost is that adding an optional request field later is a contract change for old servers; pre-1.0 that's acceptable (Q4).
- **Response schemas as a security check.** Because every response schema is written out, "visitor IDs are never returned in any response" (spec 4.4) becomes checkable: no response schema may contain a `visitorId` property, and the conformance suite can validate real responses against the schemas.
- **Linting.** A linter checks the file is valid OpenAPI and follows good-practice rules (every operation has an ID and a description, every response an example, no unused components). Run in CI on every push, it keeps the contract valid as it changes. It is the first CI this repo has.
- **No dependency in the repo.** The linter is a Node tool, run with `npx` at a pinned version. `npx` downloads it to a cache outside the repo, so no `node_modules` folder appears in this Google Drive folder.

## Scope

- `openapi.yaml` (new, repo root), OpenAPI 3.1:
  - `info.version` equal to the spec version; one server entry at the stack's root, with every path written in full (`/health`, `/api/info`, `/api/v1/…`), because most code generators ignore per-path server overrides;
  - every endpoint in `SPEC.md` section 3: `GET /health`, `GET /api/info`, `GET /api/v1/greeting`, `POST /api/v1/visits` (`201` new, `200` reused), `PATCH /api/v1/visits/{id}`, `GET /api/v1/visits` (cursor-paginated), `GET /api/v1/stats`;
  - schemas: `Visit`, `Greeting`, `Stats`, `VisitPage`, `Info` (with `Layer`), `Health`, `Problem`, `ValidationProblem`, and the request bodies;
  - every error response (`400`, `403`, `404`, `422`, `429`, `500`) as `application/problem+json`, using the problem `type` URIs from spec 4.6;
  - headers: `Server-Timing` and `X-Request-Id` on every `/api/v1/*` response, `X-Content-Type-Options: nosniff`, `Retry-After` on `429`;
  - validation rules from spec 4.3 as schema constraints, with descriptions pointing to the spec for what a schema can't express;
  - an example for every request and response.
- `.github/workflows/lint.yml` (new): lints `openapi.yaml` on every push and pull request.
- `redocly.yaml` (new): the linter's rule configuration.
- `SPEC.md`: the behaviour this plan's decisions add or change (visit ID format, unknown fields, response shapes, and info moving to `/api/info` with `apiVersions`), so the spec and the contract agree. Moving the info endpoint changes a stated rule, so the spec version moves to `0.2.0` (Q5, Q7).
- `README.md`: link to `openapi.yaml`.
- This plan, marked Done in the same commit.

**Dependencies (plan 0008):** `@redocly/cli`, pinned to an exact version, run with `npx` locally and in CI, always with `REDOCLY_TELEMETRY=off` so the lint sends no usage data. Not added to the repo.

## Out of scope

- The conformance suite, translations and the blocklist reference (later Phase 1 plans).
- A rendered documentation site (for example Redoc or Swagger UI on GitHub Pages).
- Code generation and mock servers; each stack decides in its own plans.

## Acceptance criteria

1. `openapi.yaml` is OpenAPI 3.1, and its `info.version` equals the version in `SPEC.md`.
2. It lints with no errors and no warnings using the pinned `@redocly/cli` version and `redocly.yaml`, run locally before the plan is marked Done.
3. Every endpoint in `SPEC.md` section 3 is present, with its parameters, request body, every success and error response, and headers; error responses use `application/problem+json` and the spec's problem `type` URIs.
4. No response schema contains a `visitorId` property, checked by a script over the file.
5. Every request body and response has an example, and every example validates against its schema (the linter checks this).
6. Request schemas follow the decision on unknown fields (Q4), and the length and character rules match spec 4.3.
7. `SPEC.md` and `openapi.yaml` agree; any behaviour the contract adds or clarifies is in `SPEC.md` too, with the version bumped per Q5.
8. `.github/workflows/lint.yml` runs the same lint on push and pull request. Its first run passes on GitHub; this is the one check that can only run after the push, and if it fails, the fix is a follow-up commit.
9. `README.md` links to `openapi.yaml`.
10. The commit touches only `openapi.yaml`, `redocly.yaml`, `.github/workflows/lint.yml`, `SPEC.md`, `README.md` and this plan, and this plan is marked Done in it.
11. The commit message is exactly the one in this plan's header.

## Steps

1. Daniel reviews the plan, answers the open questions and approves it.
2. Claude writes `openapi.yaml`, `redocly.yaml`, the workflow, and the `SPEC.md` and `README.md` changes.
3. Claude runs the linter locally (the `npx` call asks, per plan 0008) and the `visitorId` check, and reports the results.
4. Daniel reviews and approves, marks this plan Done, commits and pushes.
5. Claude checks the first CI run and the remaining criteria.

## Open questions

Each has a recommendation; Daniel decides.

**Q1. OpenAPI 3.1 or 3.0?** *Recommendation:* 3.1. It's the current version, its schemas are standard JSON Schema, and the tools this project is likely to use (Go and Java validators and generators, Redocly) support it. 3.0 would only be needed for an older tool that can't read 3.1, and none is planned.

**Q2. Which linter?** Options: (a) Redocly CLI; (b) Spectral (Stoplight); (c) none, just a validity check. *Recommendation:* (a). It validates 3.1 fully, checks that examples match their schemas, has a sensible built-in rule set, and can later render documentation from the same file. Spectral is equally capable and more customizable, but needs more configuration for the same result.

**Q3. Visit ID format?** Options: (a) UUID version 4 (random); (b) UUID version 7 (time-ordered); (c) whatever each database generates (a MongoDB ObjectId, a SQL integer). *Recommendation:* (b). One format across every stack keeps the contract and the conformance tests identical; time-ordered IDs sort by creation time, which suits the newest-first visit log and database indexes; and unlike sequential integers they don't reveal how many visits exist. (c) would make the contract stack-specific.

**Q4. Unknown fields in requests?** Options: (a) reject with `400` (`additionalProperties: false`); (b) ignore them. *Recommendation:* (a). Typos surface immediately, every stack behaves identically, and it's easy to test. Pre-1.0 the cost (adding a request field is a contract change) doesn't matter; it can be revisited at 1.0.

**Q5. Spec version when the contract clarifies the spec?** *Recommendation:* if writing the contract only pins down what the spec left open (ID format, exact response shapes, unknown fields), bump `SPEC.md` and `info.version` to `0.1.1`, a patch, as spec section 7 defines a clarification. If it changes a rule the spec already stated, that's a minor version (`0.2.0`) and Claude flags it before making it.

**Q6. One file or several?** *Recommendation:* one `openapi.yaml`. At seven endpoints it stays readable, and every tool handles a single file without extra steps. Splitting into files per path or schema is worth it only for much larger APIs.

**Q7. Where does a client find out which API versions a stack offers?** Today that would be `/api/v1/info`, which would disappear if v1 is ever retired. *Recommendation:* serve info at an unversioned `GET /api/info`, which, like `/health`, belongs to no single version, and add an `apiVersions` field (for example `["v1"]`) listing the versions the stack serves. This lets the UI choose a version per stack while some stacks have v2 and others don't. `SPEC.md` changes to match (section 3, section 5, and `specVersion` described per API version).

## Decisions

- **Q1.** OpenAPI 3.1.
- **Q2.** Redocly CLI, pinned, run with `npx` locally and in CI.
- **Q3.** Visit IDs are UUID version 7.
- **Q4.** Unknown fields in JSON request bodies are rejected with `400` (`additionalProperties: false`); unknown query parameters are ignored.
- **Q5.** Clarifications move the spec to `0.1.1`; anything that changes a rule the spec already stated is flagged first and would be `0.2.0`.
- **Q6.** One `openapi.yaml` file.
- **Q7.** Info moves to an unversioned `GET /api/info` (under `/api/`, so a proxy needs one rule; `/health` stays at the root). There are no versioned info endpoints. The response has an `apiVersions` list with one entry per version the stack serves: `version` (for example `v1`), `specVersion`, `status` (`current` or `deprecated`) and, when deprecated, a `sunset` date. A versioned info endpoint can be added later if a version needs more detail, as an additive change.
- **Review fixes.** From the independent review before the first commit: request schemas cap names and messages loosely (a size guard) and the server checks the exact 1–40 and 1–280 limits after normalizing, while response schemas keep the exact limits; `lang` accepts language tags (`en-US` → `en`) and falls back when unsupported, and only a non-string or over-long value is a `400`; every path is written in full under one server at the stack's root.
