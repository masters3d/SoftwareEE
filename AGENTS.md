# AGENTS.md

These are instructions for coding agents working in this repository. People should start with [README.md](README.md).

This repository holds engineering processes and their automation. The design process, [SEE-0001](designs/SEE-0001-design-process.md), has three modes: Search, Drive, and Renew. Read it before changing anything under `designs/`, `library/`, or `.github/`.

## Drafting a design (Search)

- The design ID is the design issue's number. Issue #12 is `SEE-0012`, stored in `designs/SEE-0012-<slug>.md`.
- Start from [designs/TEMPLATE.md](designs/TEMPLATE.md). Fill each section with specific content, or delete it.
- Read the Library cards (`library/repos/`) for every repository in `repos:`, and read any related designs. Link to them instead of restating them. If a card is missing, say so under Open questions instead of guessing.
- Give at least two alternatives, one of them "do nothing".
- Write Verification signals that a script could check, for example:
  - a file exists
  - a label exists
  - a workflow passes
  - a PR has a reference line
- Leave `status: proposed`. Only the owner changes status.

## Pull requests

- In the PR body, put one reference line per design the PR touches, at the start of a line: `Proposes: SEE-NNNN`, `Implements: SEE-NNNN`, or `Renews: SEE-NNNN`. If no design applies, use `Design: none`.
- Commit deliverables only. Do not commit session logs, scratch notes, analysis files, or tool metadata. Put working notes in the PR description.
- Keep each PR to one concern. If nothing changed, don't open a PR.

## Library

- Renew writes `library/repos/**`. Edit cards by hand only during Phase 1, and say so in the PR.
- The Library covers public repositories only.

## Checks

There is no build. Before opening a PR, check that the YAML files parse:

```sh
ruby -ryaml -e 'ARGV.each { |f| YAML.load_file(f) }' library/registry.yml .github/ISSUE_TEMPLATE/*.yml
```
