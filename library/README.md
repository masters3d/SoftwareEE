# Library

This folder holds reality: what each participating repository actually implements. Every card is read from the repository itself and stamped with the commit it came from, so you can start here instead of re-reading code. [SEE-0001](../designs/SEE-0001-design-process.md#the-library) defines the Library.

| Path | Contents | Written by |
|---|---|---|
| [`registry.yml`](registry.yml) | Repositories that opted in | People, through PRs |
| `repos/<owner>/<repo>.md` | One card per repository | People in Phase 1; the Renew crawler from Phase 2 |

Rules:

- Cards record facts with provenance: the file and commit each fact came from. Plans and opinions belong in designs.
- A card changes only when its facts change.
- The Library is public, so it describes public repositories only.

A repository becomes more useful here as it climbs the [crawlability levels](../designs/SEE-0001-design-process.md#crawlability-levels).
