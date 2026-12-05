# Designs

This folder holds intent: what we decided to build, and why. The process that governs it is [SEE-0001](SEE-0001-design-process.md).

A design's number is its design issue's number, so issue #12 is `SEE-0012`.

| ID | Title | Status | Owners |
|---|---|---|---|
| [SEE-0001](SEE-0001-design-process.md) | Design process: Search, Drive, Renew | proposed | @masters3d |

Update this table in your design PR. Renew will generate it once it is automated.

## Propose a design

1. Open a [Design request](https://github.com/masters3d/SoftwareEE/issues/new?template=design-request.yml). Its issue number is your design ID.
2. Copy [TEMPLATE.md](TEMPLATE.md) to `SEE-NNNN-<slug>.md`. Before filling it in, read the [Library](../library/) cards for the repositories it touches.
3. Open a PR whose body starts with `Proposes: SEE-NNNN` and mentions the design issue. Mark the PR ready for review when you want a decision.
4. The owner either accepts the design or closes the PR with a reason. To accept, the owner sets `status: accepted` and `decided:`, then merges.
