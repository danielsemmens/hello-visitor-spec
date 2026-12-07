# Hello, Visitor — Implementation Spec

- **Spec version:** 0.4.0
- **Status:** pre-1.0; the contract may still change between minor versions (section 7). How each rule was decided is in the [plans](docs/plans/).

Hello, Visitor is a small, deliberately "real" web app that is implemented once per technology stack. Every backend implements the same HTTP contract ([`openapi.yaml`](openapi.yaml)) and must pass the same black-box conformance suite (`conformance/`). A single shared frontend (Next.js, React, Redux Toolkit) talks to any backend and renders what that stack is made of.

The goal is to show the same product built with different tools, with the contract and the test suite proving that every version behaves identically.

---

## 1. What a visitor sees

1. They open a stack page, e.g. `danielsemmens.com/sandbox/developer/go-mongo`. The hub listing every stack is at `danielsemmens.com/sandbox/developer`.
2. The page greets them ("Good afternoon!") in their language and local time of day, and records a visit.
3. They can tell it their name and, optionally, leave a short message. Before either is sent, the page warns that both will be shown publicly. The greeting becomes personal ("Good afternoon, Ada!").
4. The page shows:
   - **Stack diagram:** the layers this deployment is built from, with a request animating through them using real measured timings for that request.
   - **Counters:** visits to this stack, unique visitors to this stack, and visits across all stacks; plus "N visitors named Ada here / across all stacks".
   - **Visit log:** the most recent named visits (name, message, language, time).

## 2. Concepts

| Term | Meaning |
|---|---|
| **Stack** | One deployed backend implementation, identified by a slug such as `go-mongo`. |
| **Visitor ID** | A random UUID the frontend generates once and keeps in `localStorage`. Sent in request bodies, not cookies: the frontend and API are on different domains and browsers block third-party cookies. It works as the visitor's secret, so it is never returned in any response (4.4). |
| **Visit** | One visitor's presence on one stack, identified by a UUID version 7 the server generates (time-ordered, so IDs sort by creation time). A page load within 30 minutes of that visitor's latest visit on the same stack reuses it instead of creating a new one (4.2). A visit may be given a name and a message afterwards. |
| **Stored text** | Names and messages as stored and returned: Unicode NFC, trimmed, otherwise exactly as the visitor sent them. |
| **Normalized name** | Used for "same name" counts and the word filter: Unicode NFKC, trimmed, inner whitespace collapsed to one space, lower-cased. `"  ADA  lovelace"` → `"ada lovelace"`. |

## 3. Endpoints (summary)

Full detail, including schemas, is in [`openapi.yaml`](openapi.yaml). This document explains the rules and holds the ones a schema can't express; where the two disagree, it's a bug in one of them, fixed in both at once.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Liveness and dependency check. |
| `GET` | `/api/info` | Stack metadata used to draw the stack diagram, and the API versions the stack serves. |
| `GET` | `/api/v1/greeting` | Stateless greeting preview. Records nothing. |
| `POST` | `/api/v1/visits` | Record a page load (or reuse a recent visit); returns the visit, the greeting and current stats. |
| `PATCH` | `/api/v1/visits/{id}` | Add a name and/or message to your own recent visit. |
| `GET` | `/api/v1/visits` | Visit log: named visits, newest first, cursor-paginated. |
| `GET` | `/api/v1/stats` | Counters for this stack (optionally for a given name). |

**URL versioning.** API paths carry the major API version (`/api/v1`). Two endpoints belong to no single version and stay unversioned: `/health`, which is for the host's infrastructure, not for clients, and `/api/info`, which a client reads to find out which API versions a stack serves (section 5). While the spec is `0.x`, the `v1` path stays the same even when the contract changes; `/api/v2` appears only for a breaking change after spec 1.0. A stack can then serve both versions while clients move over, and `/api/info` lists each one with the spec version it implements and whether it is being retired.

### 3.1 Cross-stack totals (not part of the backend contract)

Each stack owns its own database and knows nothing about the others. "All stacks" numbers are produced by the **site's integration layer**, a server-side component of the `danielsemmens.com` site, not by any backend and not by the browser. It reads the site's registry of deployed stacks, calls `GET /api/v1/stats` on each in parallel with a timeout, caches the combined result (so that scale-to-zero backends are not all woken on every page view), and returns one answer. If a stack doesn't answer in time, the total is marked partial ("12,431 across 4 of 5 stacks"). No stack depends on another being up.

Cross-stack visitor counts are sums of per-stack counts, so one person who visits three stacks counts three times; the site labels them accordingly. The integration layer's details (timeouts, cache lifetime, hosting) are decided in Phase 4.

## 4. Behaviour rules

### 4.1 Greeting

- **Language** comes from the `lang` field or query parameter, a language tag whose primary subtag is used, case-insensitively (`en-US` → `en`), if supported; else the best match from `Accept-Language`; else `en`. The same rule chooses the greeting's language in every response that has one.
- **Supported languages:** `en`, `es`, `fr`, `de`, `pt`. Translations live in `i18n/*.json` in this repo; implementations copy them in at build time and must not edit them. The file format, its rules and each language's review status are in [`i18n/README.md`](i18n/README.md).
- **Time of day** uses the visitor's IANA time zone (`tz`, e.g. `America/Denver`). If missing or invalid, use UTC. Hour ranges in local time: `morning` 05:00–11:59, `afternoon` 12:00–16:59, `evening` 17:00–21:59, `night` 22:00–04:59.
- **Template:** with a name, `i18n/<lang>.json` → `greeting.<timeOfDay>`, with `{name}` replaced by the display name. Without one, `greetingAnonymous.<timeOfDay>`, used as is. A separate greeting avoids a word for "visitor", which is gendered in some languages. Two times of day may share a phrase: English and French, for example, have no night-time greeting, so `night` uses the evening one.

### 4.2 Visits

- **Recording.** The frontend calls `POST /api/v1/visits` once per page load. If the same visitor ID has a visit on this stack created less than 30 minutes ago, the latest such visit is returned with `200 OK` and nothing new is recorded. Otherwise a new visit is created and returned with `201 Created`. Either way, the response includes the visit (its `id`, name and message, `null` until set, language and creation time), the greeting and current stats. A visit's language is set when it is created; the greeting in any later response uses the language chosen from that request (4.1).
- **Naming.** `PATCH /api/v1/visits/{id}` succeeds only if the `visitorId` in the body matches the visit's and the visit is less than 30 minutes old. Otherwise `403`.
- A visit's name and message can be set or replaced, but not cleared.
- A `PATCH` sets a name, a message, or both. `lang` and `tz` sent with it only shape the greeting in its response; the visit keeps the language it was recorded in.
- **A message requires a name.** A request that sets a message on a visit that has no name, and doesn't set one in the same request, is rejected with `400`.
- **Order of checks on `PATCH`.** When more than one error applies, the first in this order is returned, so every stack answers the same: `429` (rate limit) → `400` (the request's shape: unknown or invalid fields) → `404` (no such visit) → `403` (wrong visitor or too old) → `400` (a message without a name) → `422` (blocked word).
- **Visit log.** `GET /api/v1/visits` lists only visits that have a name, newest first: name, message (if any), language and time. Anonymous visits are counted but never listed.
- **Unique visitors** = distinct visitor IDs that have at least one visit on this stack.
- **Same name** = distinct visitor IDs that have at least one visit on this stack whose normalized name equals the normalized query name. A visitor who has used two names counts under both. `GET /api/v1/stats?name=…` returns this count for a given name; the stats in a visit response count the visit's name, or nothing if it has none.

### 4.3 Validation

| Field | Rule |
|---|---|
| `visitorId` | Required on POST/PATCH. UUID (any version). |
| `id` (path) | A visit ID: a lower-case UUID version 7. A well-formed ID with no visit is `404`. |
| `name` | 1–40 Unicode code points after NFC normalization and trimming. No characters in Unicode categories `Cc` (control) or `Cf` (format, which includes invisible and bidirectional-override characters). The same rule applies to the `name` query parameter of `/api/v1/greeting` and `/api/v1/stats`. |
| `message` | 1–280 Unicode code points after NFC normalization and trimming. Same character rule as `name`. Requires a name (4.2). |
| `lang` | Optional. A language tag of at most 35 characters (`en`, `en-US`); its primary subtag is used, and unsupported values fall back as in 4.1. |
| `tz` | Optional, at most 64 characters. Must be a valid IANA zone name or it is ignored. |
| `limit` | 1–50, default 20. |
| `cursor` | Optional, at most 512 characters. Must be a cursor returned by a previous `GET /api/v1/visits` response (4.5, rule 5). |

**Lengths are checked after normalizing.** The contract's request schemas only cap the raw size of a name or message (200 and 1,000 code points), as a guard against oversized input; the server checks the exact limits above after NFC normalization and trimming. That way, a stack that validates requests against the schema and one that validates by hand accept and reject exactly the same values.

**Unknown fields.** A request body may contain only the fields the contract defines; any other field is a `400`, so a misspelled field fails loudly instead of being silently ignored. Unknown query parameters are ignored, because links often carry extra ones (such as `utm_source`). A body that isn't valid JSON, or isn't sent as `application/json`, is also a `400`.

Invalid input → `400` with a problem response (4.6) listing each bad field.

### 4.4 Abuse protection

- **Rate limits** per client IP: `POST /api/v1/visits` 30/min, `PATCH /api/v1/visits/{id}` 5/min. Excess → `429` with a `Retry-After` header, in whole seconds. In-memory limits per instance are acceptable. These are starting values, to be revisited once there is real traffic.
- **Client IP.** Clients can send any `X-Forwarded-For` header they like, so only entries added by proxies we trust count. Each proxy appends the address it received the request from, so with `TRUSTED_PROXY_HOPS` = N, the client IP is the Nth entry from the right; entries further left were supplied by the client and are ignored. With N = 0 (the default), the connection's remote address is used and `X-Forwarded-For` is ignored. Each stack sets N for its host. How this works behind the site's integration layer is decided in Phase 4.
- **Word filter.** Names and messages containing a blocked entry are rejected with `422` and not stored. `GET /api/v1/greeting?name=…` rejects a blocked name the same way, so it is never shown back; `GET /api/v1/stats?name=…` doesn't filter, because it only counts and never stores or shows the name.
  - **The blocked list** is built at build time from [`moderation/`](moderation/README.md): the union of the external open list [List of Dirty, Naughty, Obscene, and Otherwise Bad Words](https://github.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words) for each supported language and our own additions in `moderation/extra.txt` (including the harmless test word `blockedtestword`, which the conformance suite uses), minus the false positives in `moderation/allow.txt`. Every entry is normalized like a name (section 2) before use.
  - **The external list is referenced, not copied:** `moderation/sources.json` pins each language's file to a commit and its SHA-256 checksum. Implementations download the files at build time, fail the build if any checksum doesn't match, and credit the list as its licence requires. No real blocked word is committed to this repo.
  - **Matching.** The text is normalized (section 2) and split into tokens: each run of letters, combining marks and digits (Unicode categories L, M and N) is one token; every other character except whitespace is a token on its own; whitespace only separates tokens. An entry is split the same way, and the text is blocked if the entry's tokens appear as consecutive tokens of the text. So `Scunthorpe` doesn't match an entry hidden inside it, a phrase matches however it is spaced, and an entry such as `a&b` matches `a & b`.

  The filter is a basic deterrent, not real moderation: misspellings, spacing and other languages get past it.
- **Visitor IDs are spoofable.** They are generated by the browser and the server can't verify them, so anyone can make up new ones. Visit and visitor counts are therefore approximate and can be inflated; the rate limits cap how fast. Because a visitor ID is what authorizes `PATCH`, **visitor IDs are never returned in any response**.
- IP addresses are never stored or logged in full.

### 4.5 Injection

Names and messages are text from one visitor shown to others, and every request field is attacker-controlled. Five rules keep that text from ever running as code:

1. **Store and return text unchanged.** Backends store names and messages as stored text (section 2) and return them unchanged. They never HTML-escape, strip or otherwise rewrite them: escaping is the job of whatever displays the text, because the right escaping depends on where it goes (HTML, JSON, logs, CSV). Every API response is JSON with `Content-Type: application/json` (or `application/problem+json` for errors) and `X-Content-Type-Options: nosniff`, so a browser never treats a response as HTML.
2. **The frontend never inserts user text as HTML.** User text is rendered only through React's normal text rendering, which escapes it. `dangerouslySetInnerHTML` is not used, and a lint rule in the site repo enforces this.
3. **Content Security Policy.** The site sends a Content Security Policy that allows only its own scripts, so that if rule 2 ever slips, injected script still doesn't run. This is part of the site (Phase 4), not the backend contract.
4. **Character rules.** Names and messages reject Unicode categories `Cc` and `Cf` (4.3), and lengths are counted in code points after NFC normalization. Names and messages are never logged.
5. **Parameterized storage access.**
   - All storage access uses parameterized queries or the driver's typed query builders. User input is never joined into a query string. For document databases, filters are built from typed values, never from JSON taken from the request, so a name like `{"$ne": null}` can't become a query operator.
   - Anything that changes a query's structure (column or field names, sort order, table or collection names) comes only from fixed allowlists in code, never from the request.
   - The pagination cursor is untrusted input even though the server created it: it is decoded, type-checked, and rejected with `400` if invalid; its values are passed to the query as parameters.
   - Each stack's database user can read and write only its own data and cannot drop or change its structure. Schema changes run under a separate user at deploy time.
   - Each stack's CI runs a static analyzer for its language, named in that stack's plan.

### 4.6 Errors

All errors use RFC 9457 `application/problem+json`:

```json
{
  "type": "https://danielsemmens.com/sandbox/developer/problems/validation",
  "title": "Invalid request",
  "status": 400,
  "detail": "2 fields are invalid",
  "errors": [
    { "field": "name", "message": "must be 1-40 characters after trimming" },
    { "field": "visitorId", "message": "must be a UUID" }
  ]
}
```

Every problem may include `requestId`, the same value as the `X-Request-Id` header. A problem never includes a visitor ID, and its `detail` and error messages never echo the values the client sent. A problem `type` is a stable identifier: clients compare it as a string, so it never changes once published. Every type is `https://danielsemmens.com/sandbox/developer/problems/<slug>`. Until the site (Phase 4) makes those URLs open documentation, each one is documented here:

- <a id="problem-validation"></a>**`validation`** (`400`): one or more fields are invalid. `errors` lists each bad field.
- <a id="problem-not-found"></a>**`not-found`** (`404`): no visit with that ID, or an unknown path.
- <a id="problem-forbidden"></a>**`forbidden`** (`403`): the `visitorId` doesn't match the visit's, or the visit is 30 minutes old or more.
- <a id="problem-blocked-content"></a>**`blocked-content`** (`422`): the name or message contains a blocked word (4.4). The response doesn't say which word.
- <a id="problem-rate-limited"></a>**`rate-limited`** (`429`): too many requests from this client IP. `Retry-After` says when to try again.
- <a id="problem-internal"></a>**`internal`** (`500`): an unexpected server error. The response includes the request ID and no internal details.

### 4.7 Cross-cutting

- **CORS:** allowed origins come from configuration (`CORS_ORIGINS`, comma-separated). The frontend is on another origin, and browsers hide response headers from it unless they are listed, so responses send `Access-Control-Expose-Headers: Server-Timing, X-Request-Id, Retry-After`, and `Timing-Allow-Origin` with the allowed origins so the browser's timing API can read `Server-Timing` too.
- **Server-Timing:** every `/api/*` response, errors included, includes a `Server-Timing` header with at least `app` (total handler time) and, when the database was used, `db`. The stack diagram animates with these numbers.
- **Logging:** one structured JSON log line per request (method, route, status, duration_ms, request_id). Request ID from the request's `X-Request-Id` if it is 1–128 characters from `A-Z a-z 0-9 . _ -`, otherwise generated, and echoed back in the `X-Request-Id` header of every response, `/health` included. Names, messages, visitor IDs and full IP addresses are never logged.
- **Config:** environment variables only. Required: `PORT`, `DATABASE_URL`, `CORS_ORIGINS`. Optional: `TRUSTED_PROXY_HOPS` (default `0`, see 4.4). Build metadata (`GIT_COMMIT`, `BUILT_AT`) is baked in at build time.
- **Health:** `/health` returns `200` with `"status": "ok"` and the state of each dependency, or `503` with `"status": "unavailable"` when a dependency can't be reached.
- **Shutdown:** finish in-flight requests on SIGTERM (up to 10 s).

## 5. `/api/info` and the stack diagram

`/api/info` describes the stack and lists the backend's layers in order from request entry to storage. The frontend adds its own layers (UI framework, state management, its host) in front.

```json
{
  "id": "go-mongo",
  "name": "Go + MongoDB",
  "version": "0.1.0",
  "commit": "a1b2c3d",
  "builtAt": "2026-12-01T18:00:00Z",
  "startedAt": "2026-12-02T09:12:44Z",
  "repo": "https://github.com/danielsemmens/hello-visitor-go-mongo",
  "apiVersions": [
    { "version": "v1", "specVersion": "0.4.0", "status": "current" }
  ],
  "layers": [
    { "role": "hosting",   "name": "Google Cloud Run", "detail": "us-central1, scale to zero" },
    { "role": "language",  "name": "Go", "version": "1.27" },
    { "role": "framework", "name": "net/http", "detail": "standard library only" },
    { "role": "driver",    "name": "mongo-go-driver", "version": "2.x" },
    { "role": "database",  "name": "MongoDB", "version": "8.0", "detail": "Atlas M0" }
  ],
  "ci": { "name": "GitHub Actions", "url": "https://github.com/.../actions" }
}
```

Allowed `role` values: `hosting`, `language`, `runtime`, `framework`, `driver`, `cache`, `queue`, `database`.

`apiVersions` lists every API version the stack serves, each with the spec version it implements and a `status`: `current`, or `deprecated` with a `sunset` date when it stops working. A client picks the newest version it supports, so while some stacks serve `v2` and others only `v1`, the frontend can use each stack's best version. The information here describes the stack, not one API version, which is why `/api/info` is unversioned.

## 6. Conformance

`conformance/` holds a black-box suite that runs against a live base URL. Every implementation runs it in CI against a freshly started instance plus a throwaway database, and publishes the pass count as a README badge. A stack is listed on the hub only when it passes 100%.

Besides the normal behaviour, the suite checks the security rules that can be seen from outside:

- No response ever contains a visitor ID.
- `<script>alert(1)</script>` stored as a name comes back unchanged, in a JSON response with `X-Content-Type-Options: nosniff`.
- Injection strings sent as names, stats queries and cursors are stored unchanged or rejected with `400`, never a `500` or wrong counts.
- A name containing `blockedtestword` is rejected with `422`.

A black-box suite can find mistakes but can't prove there are none, which is why each stack's CI also runs a static analyzer (4.5, rule 5).

## 7. Versioning

The spec uses semver: a major version for a breaking change for clients, a minor version for a new optional capability, a patch version for a clarification. While it is `0.x`, the contract may still change. Implementations report the spec version each API version implements in `apiVersions` from `/api/info`. After 1.0, breaking contract changes bump the major version and the URL version (`/api/v2`), and the hub shows a warning on stacks targeting an older major.

## 8. Out of scope for v0.1

Accounts and sign-in, editing or deleting visits after 30 minutes, real-time push updates, admin moderation UI. These are candidates for per-stack "showcase extras".
