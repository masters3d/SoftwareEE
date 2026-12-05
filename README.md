# Software Engineering Excellence (SEE)

This repository holds processes, policies, and automation that make software engineering systems better. They are built on GitHub and tested on real repositories.

The first process is **design**. Ideas become designs, designs become implementation, and implementation reality flows back automatically so designs stay true.

| Mode | Question | On GitHub |
|---|---|---|
| **Search** | What does better look like? | A design request issue, then a design PR in [`designs/`](designs/) |
| **Drive** | Who does what, with what authority? | Merging accepts the design; sub-issues go to target repositories; PRs say `Implements: SEE-NNNN` |
| **Renew** | Are we still building what we intended? | A crawler writes the [Library](library/) and opens one drift issue for each design that disagrees with reality |

The **Library** is a Library of Alexandria for participating repositories. It records what each one actually implements today, with links to the exact commit, so people and agents start from facts.

## Start here

- [SEE-0001: Design process](designs/SEE-0001-design-process.md), designed with itself
- [Request a design](https://github.com/masters3d/SoftwareEE/issues/new?template=design-request.yml)
- [Designs](designs/) and the [template](designs/TEMPLATE.md)
- [Library](library/) and its [registry](library/registry.yml)
- [The loop](library/loop.md): how each testbed repository's recent changes split across Search, Drive, and Renew
- [AGENTS.md](AGENTS.md), for coding agents

## Lineage

Search, Drive, and Renew come from the Objective Function in [masters3d/ingenio](https://github.com/masters3d/ingenio). This repository applies that vocabulary to engineering processes and does not depend on ingenio.
