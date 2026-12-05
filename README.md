# Hello, Visitor

Hello, Visitor is a common, small application, built repeatedly on different tech stacks, with a shared contract and test suite proving every version behaves the same. The intent of this codebase is 1) to familiarize myself with new technologies; 2) demonstrate at least a minimal familiarity with them; 3) showcase my AI-assisted development style.

Each individual implementation greets you by name in your language with the time of day, counts visits (to that stack, across all stacks, and from people who share your name), keeps a short visit log, and draws a live diagram of the technology it runs on.

You can try every version at **danielsemmens.com/sandbox/developer** (coming soon).

## How the repos fit together

| Repo | What it holds |
|---|---|
| **hello-visitor-spec** (this repo) | The spec, the API contract, shared translations, the conformance test suite, and the project roadmap. |
| `hello-visitor-<stack>` | One backend implementation per stack, e.g. `hello-visitor-go-mongo`. Each one must pass the conformance suite. |
| `danielsemmens.com` | The personal site, including the `/sandbox/developer` hub and the shared React/Redux frontend for every stack. |

## How it's built

Every commit starts as a written plan with acceptance criteria. The plan is reviewed and approved before any code is written, the code is reviewed before it is committed, and the plan is checked in alongside the code under `docs/plans/`. Each step in each cycle includes significant conversation between developer (me) and AI (Claude) for the purpose of 1) understanding; 2) quality; 3) validation.

The code is written with AI assistance (Claude). The design decisions, reviews and acceptance criteria are mine, and the plans show how each decision was reached.

- [Spec](SPEC.md): what every implementation must do
- [API contract](openapi.yaml): the OpenAPI description every backend implements
- [Workflow](docs/WORKFLOW.md): how every change is planned, approved and committed
- [Roadmap](docs/ROADMAP.md)
- [Plans](docs/plans/)

## Status

Phase 1: writing the spec. Nothing is deployed yet.

## License

[MIT](LICENSE)
