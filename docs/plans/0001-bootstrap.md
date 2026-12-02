# 0001 — Set up the project repo and roadmap

**Repo:** hello-visitor-spec
**Status:** Done
**Date:** 2026-12-02
**Commit message:** `0001-bootstrap: docs(roadmap): add roadmap, plan template and license`

## Context

Hello, Visitor is one app built on many technology stacks, with a shared spec and
test suite. This repo is the project's home: it holds the spec, the contract, the
conformance tests, and the cross-repo roadmap. Before any spec or code lands, we
need the repo itself and the working agreement that every later commit follows.

## Goal

A public repo containing the roadmap and the plan template, so every later commit
follows the same plan → approve → code → approve → commit → push process.

## Concepts

- **Commit messages reference their plan.** Every commit message starts with the
  plan it implements, followed by a Conventional Commits type and scope and a short
  summary:

  ```
  0001-bootstrap: docs(roadmap): add roadmap, plan template and license
  ```

  The plan prefix links each commit to the reasoning behind it in
  `docs/plans/`. The Conventional Commits part (`docs`, `feat`, `fix`, `test`,
  `ci`, …) lets readers scan history by kind of change.
- **GitHub CLI sign-in.** `gh auth login` signs in through the browser and stores a
  token in the macOS Keychain. `gh auth setup-git` then lets git push with that
  token, so no passwords or keys sit in files.
- **Plans as code.** Plans are versioned next to the code they describe, so the
  reasoning behind each change travels with it.

## Scope

- `git init` with `main` as the default branch.
- `README.md`: what the project is, how the repos fit together, status.
- `docs/ROADMAP.md`: Phases 0–6 plus the planned AI collaboration record.
- `docs/plans/TEMPLATE.md`: the template every plan follows.
- `docs/plans/0001-bootstrap.md`: this plan.
- `LICENSE`: MIT.

## Out of scope

- `SPEC.md` stays uncommitted; it is reviewed and revised in 0002.
- `openapi.yaml`, translations, blocklist and conformance tests come later.

## Acceptance criteria

1. `github.com/danielsemmens/hello-visitor-spec` exists, is public, and has `main`
   as its default branch.
2. `main` has exactly one commit, containing only the five files above. `SPEC.md`
   is not in it.
3. The commit message starts with `0001-bootstrap: `, follows it with a
   Conventional Commits type and scope, and ends with a `Co-Authored-By: Claude`
   line.
4. The README explains the project and links to the roadmap.
5. `TEMPLATE.md` includes an Acceptance criteria section placed before Steps, and
   this plan follows it.
6. Daniel approved the file contents before the commit and push.

## Steps

1. Install the GitHub CLI to `~/.local/bin` (checksum verified).
2. Write the five files above.
3. Daniel reviews and approves the files.
4. Daniel signs in with `gh auth login`, creates the public repo, commits and pushes.

## Open questions

None.
