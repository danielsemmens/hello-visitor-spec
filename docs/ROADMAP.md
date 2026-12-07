# Roadmap

Phases are agreed in principle. The details of each phase are planned and discussed when we reach it, one commit plan at a time.

## Phase 0 — Setup

- Tools: Go, GitHub CLI, Podman (for running MongoDB locally and in tests).
- Accounts: MongoDB Atlas (free tier), Google Cloud (with a budget alert), and later AWS.
- Working agreement: every commit has a plan in `docs/plans/` with acceptance criteria, approved before code is written; code is approved before it's committed.

## Phase 1 — Spec v0.1 (this repo)

- Review and finalize `SPEC.md`.
- `openapi.yaml`: the HTTP contract every backend implements.
- `i18n/`: greeting translations (en, es, fr, de, pt).
- `moderation/`: the word filter's lists. The external list is referenced by pinned commit and checksum rather than committed, so no real blocked word is in the repo.
- `conformance/`: black-box tests run against a live instance. Passing 100% is the definition of done for every backend.

## Phase 2 — Go + MongoDB backend (`hello-visitor-go-mongo`)

- Go standard library HTTP server, official MongoDB driver, structured JSON logs.
- Endpoints: health, info, greeting, visits, visit log, stats.
- Validation, word filter, rate limiting, `Server-Timing`, CORS, graceful shutdown.
- Unit tests, integration tests against a real MongoDB, and the conformance suite.
- Container image built from a multi-stage Dockerfile.

## Phase 3 — Backend CI/CD (Google Cloud)

- GitHub Actions: lint, test, and run conformance on every push; build and deploy to Cloud Run on every merge to `main`.
- Keyless deploys with Workload Identity Federation.
- Database connection string in Secret Manager; a database user limited to one database.
- Custom subdomain for the API (domain registered at Namecheap).
- Budget alert. Target cost: about $0–5/month; ceiling $50/month.

## Phase 4 — Site and shared frontend (`danielsemmens.com`)

- Next.js, TypeScript, Redux Toolkit.
- `/sandbox/developer` hub and `/sandbox/developer/[stack]` pages: greeting, stack diagram, counters, visit log.
- **Integration layer:** a server-side Next.js Route Handler that collects stats from every deployed stack, applies timeouts, caches the result, and returns one combined answer (with partial results when a stack is down). The browser never calls every stack itself.
- Hosting chosen in this phase (the integration layer needs a server runtime).
- The wider "living résumé" site (positioning, About, Projects, leadership philosophy) is planned separately; it is not stubbed here.

## Phase 5 — Polish

- READMEs with "How this was built", decision records, conformance badges, screenshots.

## Phase 6+ — More stacks

- Next: **Spring Boot on AWS** (database to be decided).
- Each new stack = a new repo + one entry in the site's stack registry. Passing the conformance suite is what gets it listed.

## Ongoing — AI collaboration record (planned)

- For each plan → commit, a summary of the conversation that produced it.
- A rating for how effective that conversation was. Conversations that ask questions and challenge assumptions score higher than "plan → approve → approve → merge". The aim is to show, and measure, that AI-assisted development is closer to a tech lead's skill set than a developer's.
- Starts after the first few commits; format to be designed then.
