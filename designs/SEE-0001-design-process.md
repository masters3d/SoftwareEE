---
id: SEE-0001
title: "Design process: Search, Drive, Renew"
status: proposed
owners: ["@masters3d"]
authors: ["@masters3d", "Copilot"]
repos: ["masters3d/SoftwareEE", "masters3d/masters3d.github.io", "masters3d/ingenio", "masters3d/dactyl-cc"]
created: 2026-12-05
decided:
supersedes:
superseded_by:
---

# SEE-0001: Design process: Search, Drive, Renew

Design issue: [#1](https://github.com/masters3d/SoftwareEE/issues/1)

## Summary

Designs across my repositories are written, decided, implemented, and kept true on GitHub using three modes:

- **Search** turns a problem into an accepted design.
- **Drive** turns an accepted design into owned, tracked work in the repositories that implement it.
- **Renew** continuously reads what is actually implemented, records it in a shared **Library**, and reports where reality and design disagree.

The Library is how context is shared. It is one place that describes every participating repository as it is today, with links to the exact commit. Any author, human or agent, starts from those facts instead of rediscovering them.

## Problem

1. **Designs have no common shape or home.** Ideas live in notes, issues, or one repository's docs. There is no consistent template, decider, or status.
2. **Context is rediscovered, not shared.** Every new design, and every agent session, re-reads code across repositories to learn what exists. Nothing durable holds that knowledge.
3. **Designs rot after merge.** The implementation moves on and the document doesn't. The [Rust RFC process][rust] says it plainly: "we cannot expect every merged RFC to actually reflect what the end result will be". A stale design misleads more than a missing one.
4. **The loop is invisible.** Nothing shows whether a repository's recent work was exploring, building, or maintaining, or how much of it agents did. So nobody can see where Search was skipped or where Renew is missing.

An earlier attempt to automate design generation, ingenio's INGENIO-1 cognitive CI (see [Context](#context)), showed that producing documents is easy and producing signal is not.

## What better looks like

Goals:

- A problem becomes a reviewable design from one issue form, drafted by a person or an agent.
- Every design has one hub, its issue. The hub shows the discussion, the design PR, implementation work in any repository, and any drift.
- Every participating repository has a current Library card. The card says what the repository is, how to work in it, and which designs it implements, and is stamped with the commit it was read from.
- The loop is visible. Anyone can see how each participating repository's recent changes split across Search, Drive, and Renew, who made them (a person, an agent, or both), and which ones trace to a design.
- When design and implementation disagree, exactly one issue says so, and a person resolves it.
- Agents take on more of each mode over time through explicit grants written into this design.

Non-goals:

- Replacing code review, issue tracking, or project management.
- Making this repository about Quest Engine. Search, Drive, and Renew are borrowed vocabulary.
- Unattended autonomy. People own decisions.
- Describing private repositories in a public Library.

## Context

**Lineage.** In [ingenio](https://github.com/masters3d/ingenio), the Objective Function has three sub-pillars, each with a guiding question. This design gives each one a GitHub workflow.

| ingenio sub-pillar | Guiding question | Here |
|---|---|---|
| Search (prospective) | What does better look like, together? | Proposing and deciding designs |
| Drive (actuation) | What can we each control, and how do we share it? | Owning and implementing designs, with an explicit agent action space |
| Renew (retrospective) | Are we still aligned? | Detecting and resolving drift between design and reality |

This design also borrows from other ingenio pillars:

- trust gradients: agents first suggest, then open PRs, then merge
- crawl, index, and refresh with staleness detection, from Contextual Awareness
- "never automate inefficiency" and Jidoka, from Systematic Improvement

**Lessons from INGENIO-1 cognitive CI** (ingenio, September 2025). INGENIO-1 was an automated issue → spec → PR pipeline.

| What happened | Rule here |
|---|---|
| 28 of the 37 `VISION.md` files in `specs/` are the same generated text with only the issue title changed | A person reviews generated designs; leftover template text blocks review |
| An hourly cron produced 31 "Process issues and update cognitive context" commits | Write only when facts change; skip repositories whose HEAD has not moved |
| `git add .` committed session metadata; [ingenio#44](https://github.com/masters3d/ingenio/pull/44) contained only `SESSION_CONTEXT.yml` | Commit deliverables only; logs go to the job summary |
| Overlapping triggers raced and opened duplicate PRs | One concurrency group per workflow; idempotent outputs (one rolling PR, one issue per drift) |
| Fix and analysis notes piled up at the repository root | Working notes live in the PR or issue that needed them |

**Prior art.** These processes share a pattern: numbered documents, a template, an explicit status, a named decider, and asynchronous review.

- [Swift Evolution][swift]
- [Rust RFCs][rust]
- [Oxide RFDs][oxide]
- [Go proposals][go]
- [Google design docs][google]
- [ADRs][adr]
- [design reviews in Microsoft's engineering playbook][ms]

None of them mechanically checks that an accepted design is still true. Renew fills that gap.

## Proposal

### Principles

1. **Intent and reality are separate artifacts.** Designs (`designs/`) record intent. Library cards (`library/`) record reality. Renew compares them, and neither silently overwrites the other.
2. **People own decisions; automation owns facts.** Automation proposes, and a human owner decides.
3. **Pull, don't push.** A central crawler reads participating repositories. Repositories opt in by following light conventions, not by installing machinery.
4. **Signal over volume.** If nothing changed, nothing is written. Each drift gets exactly one issue.
5. **Everything is a GitHub artifact.** Issues, PRs, files, labels, and Actions. No side database, no wiki.
6. **Earn automation.** Do a step by hand until it is clearly useful, then automate it: question, delete, simplify, accelerate, automate.
7. **Trust is explicit and grows.** Each mode states what agents may do unattended. Grants expand only by amending this design.
8. **Respect visibility.** The public Library describes public repositories only.

### The loop

```mermaid
flowchart LR
  Q([Design issue]) --> S
  S["Search<br/>design PR in designs/"] -->|"merge = accepted"| D["Drive<br/>sub-issues in target repos<br/>PRs say Implements: SEE-NNNN"]
  D -->|"code lands"| R["Renew<br/>crawl, write Library cards,<br/>check verification signals"]
  R -->|"cards ground new designs"| S
  R -->|"drift: amend or supersede"| S
  R -->|"drift: fix implementation"| D
```

### Design identity

- Every design starts as an issue in this repository, opened with the [Design request][form] form. This is the **design issue**.
- The issue number is the design ID. For example, issue #12 is `SEE-0012`, stored at `designs/SEE-0012-<slug>.md`.
- IDs never collide and need no coordination. Go proposals (issue numbers) and Rust RFCs (PR numbers) work the same way.
- The design issue stays the hub for the design's whole life:
  - discussion during Search
  - implementation sub-issues during Drive
  - drift sub-issues during Renew

### Search

*What does better look like?*

1. **Request.** Open a design issue with the [Design request][form] form. It gets the labels `design` and `mode:search`.
2. **Draft.** A person, or Copilot coding agent assigned to the issue, copies [TEMPLATE.md](TEMPLATE.md) to `designs/SEE-NNNN-<slug>.md`. Before writing, the drafter reads the Library cards for the affected repositories and any related designs, and links to them rather than restating them.
3. **Open the PR.** The PR body starts with `Proposes: SEE-NNNN` and mentions the design issue. A draft PR is still being written. Ready for review means the author wants a decision.
4. **Exit criteria**, checked in review:
   - The problem and goals are agreed.
   - There are at least two alternatives, one of them "do nothing".
   - Every affected repository is listed in `repos:`.
   - Every Verification signal is something a script could check.
   - No template text is left over.
5. **Decision.**
   - To accept, the owner approves, the last commit sets `status: accepted` and `decided:`, and the PR is merged.
   - To reject, the owner closes the PR with a short reason and closes the design issue as not planned.
   - Rejected designs stay findable through the `design` label.

### Drive

*Who does what, with what authority?*

1. **Mark the mode.** On acceptance, the design issue's label changes from `mode:search` to `mode:drive`. In v1 this is done by hand.
2. **Break down the work.** Each step of the design's Drive plan becomes a sub-issue in the repository where the work happens; GitHub supports cross-repository sub-issues. Each sub-issue is assigned to a person or to Copilot coding agent.
3. **Reference the design.** Every implementing PR, in any repository, has the line `Implements: SEE-NNNN` in its body. This is the one convention a target repository needs for traceability, and it is what the crawler reads.
4. **Agent action space (v1).** Agents may create branches, open PRs, and comment. People review and merge.
5. **Close the hub.** When every sub-issue is closed and Renew reports the design as verified, the design issue is closed as completed.

### Renew

*Are we still building what we intended?*

Renew is a crawler plus a comparator. From Phase 2 it runs as a GitHub Actions workflow, on a schedule and on demand, and later on events in participating repositories. Until then, a person runs the same steps by hand. In Phase 1 that means running the crawler, `tools/crawl.py`, and reviewing its output in a PR.

1. **Crawl.** For each repository in [`library/registry.yml`](../library/registry.yml), read facts deterministically from the default branch:
   - purpose, from the README
   - how to build and test, from AGENTS.md
   - languages, layout, workflows, and releases
   - designs referenced by merged PRs
   - repository-local designs
   - recent changes on the default branch, and open PRs, each sorted into a mode (the loop view)

   Skip repositories whose HEAD has not moved.
2. **Record.** Write `library/repos/<owner>/<repo>.md` only when its facts changed. Each fact links to the file and commit it came from. In v1, all Renew writes go through one rolling PR (`renew/library`) that a person merges.
3. **Compare.** For each accepted design, evaluate its Verification signals against the Library. The result is computed on every run and is not a design status:
   - **verified**: all signals pass
   - **drifted**: at least one signal fails
   - **stale**: the signals could not be evaluated
4. **Report.**
   - When the result changes, the rolling PR updates the design's As-built section.
   - When a design drifts, Renew opens or updates the design's single drift issue, `Drift: SEE-NNNN`. It has the labels `mode:renew` and `drift`, is a sub-issue of the design issue, and is assigned to the design's owners.
5. **Resolve.** A person picks one of three outcomes:

   | Resolution | Change | Back to |
   |---|---|---|
   | Amend the design to match reality | PR with `Renews: SEE-NNNN` | Search |
   | Fix the implementation | PR with `Implements: SEE-NNNN` in the target repository | Drive |
   | Replace the design | New design issue; the new design sets `supersedes: SEE-NNNN` | Search |

### Status

The `status` field in front matter records **decisions only**, so it changes only through reviewed PRs.

```mermaid
stateDiagram-v2
  [*] --> proposed: design PR opened
  proposed --> accepted: owner merges
  proposed --> [*]: PR closed, rejected
  accepted --> superseded: newer design accepted
  accepted --> withdrawn: owner withdraws
```

Progress and verification are facts, so automation maintains them:

- **Progress** is shown by the design issue's sub-issues, which GitHub tracks natively.
- **Verification** (verified, drifted, or stale) lives in the design's As-built section.

### PR reference lines

A PR body names each design it touches on its own line, at the start of the line.

| Line | Mode | Meaning |
|---|---|---|
| `Proposes: SEE-NNNN` | Search | A new design, or a change of intent to an existing one |
| `Implements: SEE-NNNN` | Drive | Implements all or part of an accepted design |
| `Renews: SEE-NNNN` | Renew | Brings an accepted design in line with reality |
| `Design: none` | — | No design applies (most small changes) |

The crawler strips HTML comments, then matches `^(Proposes|Implements|Renews): SEE-\d{4,}`. Target repositories need only the first three lines. A PR with none of them is treated as `Design: none`.

### The Library

The Library is a Library of Alexandria for participating repositories. It holds the current, crawled state of each one, readable without cloning anything.

- [`library/registry.yml`](../library/registry.yml) lists the repositories that opted in.
- `library/repos/<owner>/<repo>.md` holds one card per repository.
  - The body covers purpose, how to build and test, layout, the designs it implements (with their PRs), open drift, and crawlability level.
  - The front matter records `repo`, `sha`, and `crawled`.
- `library/loop.md` is the loop view. It sorts each repository's recent changes into Search, Drive, and Renew, and shows the evidence for each one. A change with a [reference line](#pr-reference-lines) is sorted exactly and counts as traced. Any other change is sorted by its labels, files, commit type, or title, so its mode is a best guess with its evidence shown.
- Cards hold facts with provenance. Opinions and plans belong in designs. Agent-written summaries come later, clearly marked and reviewed.
- Phase 1 cards are written by hand. The Phase 2 Renew design specifies the card format and how the crawler runs on its own.

### Crawlability levels

Participating repositories climb a ladder, and the crawler reports each repository's level on its card.

| Level | The repository provides | The Library gains |
|---|---|---|
| L0 Listed | An entry in `registry.yml` | Metadata: languages, topics, activity, releases |
| L1 Described | A README stating its purpose, and an `AGENTS.md` with build and test commands | What it is and how to work in it |
| L2 Traced | PRs use `Proposes:`, `Implements:`, or `Renews:` | Which designs are implemented where, by which PRs |
| L3 Verified | Designs that touch it have checkable Verification signals | Automatic verified or drifted results |

### Roles

| Role | Who | Does |
|---|---|---|
| Owner | @masters3d, via [CODEOWNERS](../.github/CODEOWNERS) | Accepts or rejects designs; resolves drift |
| Author | Person or agent | Drafts and revises designs |
| Implementer | Person or agent | Works Drive sub-issues |
| Crawler | Renew workflow | Records facts; never decides |

### GitHub mapping

| Concept | GitHub primitive |
|---|---|
| Design hub | Issue from the [Design request][form] form; labels `design` and `mode:*` |
| Design document | `designs/SEE-NNNN-<slug>.md` with YAML front matter |
| Review and decision | PR; CODEOWNERS requests the owner's review; merge accepts, close rejects |
| Implementation work | Cross-repository sub-issues of the design issue |
| Traceability | PR reference lines |
| Agent instructions | [`AGENTS.md`](../AGENTS.md), read by Copilot coding agent and other agents |
| Library | `library/registry.yml` and `library/repos/**` |
| Crawler and comparator | GitHub Actions workflow: scheduled and `workflow_dispatch` triggers, one concurrency group |
| Drift | One issue per design; `drift` label; sub-issue of the design issue |
| Propagation (later) | Default PR template in `masters3d/.github`; autolink `SEE-` to this repository's issues |

Copilot Automations are scoped to one repository, so they can't crawl across repositories. They do fit in-repository steps later, such as drafting a design when a request arrives.

## Alternatives considered

1. **Do nothing.** It costs nothing, and every problem above remains.
2. **Central designs, no crawler.** Designs live here and As-built is updated by hand. This is simple, but it relies on discipline, which is exactly what decays.
3. **Repository-local designs only.** Each repository keeps its own `designs/`. Context stays siloed, cross-repository designs have no home, and nothing shows the whole system.
4. **Wiki or external tool.** It isn't versioned with code, isn't reviewed in PRs, and is invisible to agents working in a repository.
5. **Fully autonomous pipeline** (issue → generated design → auto-merged PR), as in INGENIO-1. This was already tried, with the results listed in [Context](#context). It stays the far end of the trust gradient, approached one explicit grant at a time.

**Chosen: a hybrid.**

- Designs, the Library, and the crawler live here.
- Implementation, and optionally repository-local designs, live in the target repositories.
- PR reference lines connect the two.

## Drive plan

| Phase | Deliverable | Where | Agent may |
|---|---|---|---|
| 0. Bootstrap | This design, the template, issue form, PR template, CODEOWNERS, AGENTS.md, and registry | SoftwareEE (this PR) | Draft; a person merges |
| 1. Expose the loop | Testbed repositories added to the registry; the hand-run crawler `tools/crawl.py` writes the loop view; first cards written by hand; PR reference lines adopted in the testbed | SoftwareEE and testbed | Run the crawler and draft cards; a person merges |
| 2. Automated Renew | New design *Library crawler and Renew*: crawler and comparator workflow, card format, verification signal format, drift issues | SoftwareEE | Open the rolling `renew/library` PR; never merge |
| 3. Agent-assisted Search | Copilot drafts designs from requests; agent-written card summaries behind review | SoftwareEE | Draft designs and summaries |
| 4. Propagate | Event-driven Renew, default PR template in `masters3d/.github`, `SEE-` autolinks, optional Project board and Pages | All participating repositories | Decided by amendment |

Phase 0 ships with this proposal, because the process needs its own templates before it can review itself. Phase 1 makes the loop visible before anything runs on its own. A person runs the crawler and reviews its output in a PR. The output lists the sorting rules and shows the evidence for every row, so wrong sorting is easy to spot and fix before Phase 2 schedules the crawler (principle 6). Cards stay hand-written in Phase 1, which shows which facts matter before extraction is automated.

## Verification

Each signal is written so a script can check it. The Phase 2 Renew design defines the machine-readable form.

| Signal | Check |
|---|---|
| Search entry point | `.github/ISSUE_TEMPLATE/design-request.yml` exists |
| Template | `designs/TEMPLATE.md` exists and contains the headings Problem, Alternatives considered, Verification, and As-built |
| Decision authority | `.github/CODEOWNERS` assigns an owner to `*` or `designs/` |
| Reference lines | `.github/pull_request_template.md` contains `Proposes:`, `Implements:`, and `Renews:` |
| Traceability in use | After Phase 1, each testbed repository has at least one merged PR with a reference line |
| Loop is visible | After Phase 1, `library/loop.md` has a section for every repository in `registry.yml`, and every row shows its evidence |
| Library is current | After Phase 2, every registry entry has a card, and the Renew workflow has succeeded within the last 7 days |
| Signal over volume | After Phase 2, at most one open `drift` issue per design, and no Renew commit when no repository changed |
| Process is used | At least one design other than SEE-0001 is accepted through the Design request form |

## Open questions

1. **Testbed.** Resolved: a few repositories that together show the whole loop. They are masters3d.github.io (the blog), ingenio (where the vocabulary started), dactyl-cc (a recent rewrite), and SoftwareEE itself. Other repositories, such as the ZMK keyboard configs, join through a registry PR when they're active.
2. **Repository-local designs.** Should target repositories keep their own `designs/` for the crawler to index? If so, how are those designs identified?
3. **Private repositories.** Should they be excluded, listed as metadata only, or kept in a private Library in a separate private repository?
4. **Cross-repository identity.** Reading public repositories needs only `GITHUB_TOKEN`. Creating sub-issues or dispatching workflows in other repositories needs a GitHub App or a fine-grained token. Which should it be?
5. **Copilot Automations.** They aren't enabled on this repository today. Should they be enabled for in-repository steps?
6. **Publishing.** Is `library/` enough, or should the Library also be published with GitHub Pages?

## As-built

*Maintained by Renew after acceptance.* Until Phase 2 automates Renew, a person updates this section in a `Renews:` PR: they run the crawler, check each Verification signal, and record the result.

Last checked 2026-12-05, at the head of the stack that bootstraps this design ([#2], [#3], [#4]), before it merged.

**Result: drifted.** One signal fails: *Process is used*. The failure is in this design, not in what was built. See [Findings](#findings).

| Signal | Result | Evidence |
|---|---|---|
| Search entry point | Pass | `.github/ISSUE_TEMPLATE/design-request.yml` exists |
| Template | Pass | `designs/TEMPLATE.md` has all four headings |
| Decision authority | Pass | `.github/CODEOWNERS` assigns `*` to @masters3d |
| Reference lines | Pass | `.github/pull_request_template.md` names all three lines |
| Traceability in use | Not due until Phase 1 ends | No testbed repository has merged a PR with a reference line. SoftwareEE's first are [#2], [#3], and [#4]. |
| Loop is visible | Pass, before it's due | [`library/loop.md`](../library/loop.md) has a section for each of the 4 registry entries, and every row shows its evidence |
| Library is current | Not due until Phase 2 ends | |
| Signal over volume | Not due until Phase 2 ends | |
| Process is used | Fail | SEE-0001 is the only design |

### Built

| Phase | Deliverable | State |
|---|---|---|
| 0. Bootstrap | Everything listed in the Drive plan | Built in [#2] |
| 1. Expose the loop | Testbed added to the registry | Built in [#3] |
| 1. Expose the loop | The hand-run crawler, [`tools/crawl.py`](../tools/crawl.py), writes the loop view | Built in [#3] |
| 1. Expose the loop | First cards, written by hand | Not started |
| 1. Expose the loop | PR reference lines adopted in the testbed | Not started |

The crawler differs from the proposal in three ways:

- It reports each repository's crawlability level in the loop view, because there are no cards yet.
- It counts a repository as L1 when a README and an `AGENTS.md` exist at its root. It doesn't read either file.
- It doesn't skip repositories whose HEAD hasn't moved. Each run reads every repository and rewrites `loop.md`.

### Findings

For the owner to resolve, here or in the Phase 2 Renew design:

1. *Process is used* can't pass on the day this design is accepted, so SEE-0001 reads as drifted from the start. Give the signal a deadline, such as 90 days after acceptance. Also define how a signal that isn't due yet counts toward the result.
2. `loop.md` changes on every run, because it states the run date and its 365-day window moves. To meet *Signal over volume*, the scheduled crawler must commit only when rows change.
3. The blog keeps its agent instructions in `plans/agents.md`, not a root `AGENTS.md`, so it reads as L0. Decide whether L1 also accepts other instruction files, such as `.github/copilot-instructions.md`.

[#2]: https://github.com/masters3d/SoftwareEE/pull/2
[#3]: https://github.com/masters3d/SoftwareEE/pull/3
[#4]: https://github.com/masters3d/SoftwareEE/pull/4

[form]: https://github.com/masters3d/SoftwareEE/issues/new?template=design-request.yml
[swift]: https://github.com/apple/swift-evolution/blob/main/process.md
[rust]: https://github.com/rust-lang/rfcs#readme
[oxide]: https://oxide.computer/blog/rfd-1-requests-for-discussion
[go]: https://github.com/golang/proposal#readme
[google]: https://www.industrialempathy.com/posts/design-docs-at-google/
[adr]: https://github.com/joelparkerhenderson/architecture-decision-record
[ms]: https://github.com/microsoft/code-with-engineering-playbook/tree/main/docs/design/design-reviews
