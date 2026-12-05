# Library

This folder holds reality: what each participating repository actually implements. Every card is read from the repository itself and stamped with the commit it came from, so you can start here instead of re-reading code. [SEE-0001](../designs/SEE-0001-design-process.md#the-library) defines the Library.

| Path | Contents | Written by |
|---|---|---|
| [`registry.yml`](registry.yml) | Repositories that opted in | People, through PRs |
| [`loop.md`](loop.md) | The loop view: each repository's recent changes, sorted into Search, Drive, and Renew | [`tools/crawl.py`](../tools/crawl.py), run by a person |
| `repos/<owner>/<repo>.md` | One card per repository | People in Phase 1; the Renew crawler from Phase 2 |

Rules:

- Cards record facts with provenance: the file and commit each fact came from. Plans and opinions belong in designs.
- A card changes only when its facts change.
- `loop.md` is generated. To change it, change the registry or the sorting rules in `tools/crawl.py`, then rerun the crawler.
- The Library is public, so it describes public repositories only.

A repository becomes more useful here as it climbs the [crawlability levels](../designs/SEE-0001-design-process.md#crawlability-levels).

## Refreshing the loop view

The crawler needs Python 3 and the [GitHub CLI](https://cli.github.com/), signed in. It only reads from GitHub. Run it from the repository root, then open a PR with the new `loop.md`:

```sh
python3 tools/crawl.py            # the last 365 days
python3 tools/crawl.py --days 90  # a shorter window
```
