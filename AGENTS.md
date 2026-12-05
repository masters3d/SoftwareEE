# AGENTS.md

These are instructions for coding agents working in this repository. People should start with [README.md](README.md).

SoftwareEE is a gallery that reflects reality. It is not a workshop.

## Rules

- Don't add designs, proposals, plans, drafts, or notes. They belong in the workshop: the project's own repository, or [async-design-forum](https://github.com/masters3d/async-design-forum) for designs that span projects. `tools/check.py` fails on paths that look like them.
- Don't edit `library/state.md` or `library/loop.md` by hand. Change `tools/crawl.py` or `library/registry.yml`, then rerun the crawler. Each exhibit carries a digest of its content, and `tools/check.py` fails when they don't match.
- Keep exhibits deterministic. Write only dates that belong to the facts, never the time of the crawl, so a crawl that finds nothing new changes nothing.
- Keep the crawler read-only. Commit regenerated exhibits together with the change to the crawler or registry that caused them. The weekly crawl commits the rest.
- List only public repositories in the registry, because the exhibits are public. Don't write private repository names anywhere in this repository.
- Keep each pull request to one concern, and commit deliverables only. Put working notes in the pull request description.

## Commands

```sh
python3 -m unittest discover -s tools   # tests, offline
python3 tools/check.py                  # gallery rules, offline
python3 tools/crawl.py                  # recrawl; needs gh, signed in
```
