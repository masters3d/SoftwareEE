# The library

Everything in this folder except this README and [registry.yml](registry.yml) is an exhibit that [tools/crawl.py](../tools/crawl.py) wrote. The exhibits show what is true now in the repositories in the registry.

| Exhibit | Shows |
|---|---|
| [state.md](state.md) | The state of the world: what each repository released, whether checks pass on it, what has landed but isn't released, what's open, and what needs a person. |
| [loop.md](loop.md) | How each change in the last year moved through Search, Drive, and Renew, with the evidence for each. |

## Reading an exhibit

- Every fact links to where it came from on GitHub. Every date belongs to a fact, not to the crawl.
- An exhibit changes only when reality does, so its history is the history of the state of the world. See [the history of state.md](https://github.com/masters3d/SoftwareEE/commits/main/library/state.md).
- If something looks wrong, fix it at the source or in the crawler. Don't edit the exhibit.

## Search, Drive, and Renew

The loop sorts each change into one of three modes, named after the three forces of the [Quest Engine](https://masters3d.com/blog/quest-engine-the-why/):

- **Search** finds out what is true and what could be better: research, designs, and proposals. It starts here, from the state of the world, not from an old design.
- **Drive** changes the world: features, pages, and posts. It happens in the workshop.
- **Renew** compares what happened with what was expected, then repairs and improves: fixes, upkeep, and retirements. The crawl does the comparing, and the [findings](state.md#findings) are where the next Search starts.

## Adding a repository

Add an entry to [registry.yml](registry.yml) in a pull request. The repository must be public. The pull request's checks crawl every entry, so you'll see whether the new one can be read.
