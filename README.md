# SoftwareEE

Software Engineering Excellence is a reflection of reality. It shows what the repositories it watches have actually released, whether checks pass on it, and what is still on its way. Nobody writes this by hand. A crawler reads it from GitHub every week, so it can't drift from the truth the way a design does.

Start with [the state of the world](library/state.md). [The loop](library/loop.md) shows how the work got there.

## A gallery, not a workshop

| | Gallery: this repository | Workshop |
|---|---|---|
| Shows | What is: releases, checks, unreleased and open work, and the loop | What could be: designs, proposals, plans, drafts, and discussion |
| Written by | The crawler, on a schedule | People and agents, in pull requests and discussions |
| Changes when | Reality changes | Someone has an idea |
| Lives in | [library/](library/) | Each project's own repository, and [async-design-forum](https://github.com/masters3d/async-design-forum) for designs that span projects |

A design is a snapshot of what someone wanted at one moment. It helps while the work is in flight and goes stale once the work ships, so designs stay in the workshop, dated. The gallery holds only what the crawler can check. Even the design process behind this gallery, [SEE-0001](https://github.com/masters3d/async-design-forum/issues/7), lives in the workshop.

The two meet through links. The state of the world lists the open pull requests that will change it next. A proposal in the workshop starts from what an exhibit shows. When the crawl finds drift, such as a change that was never released, the fix starts in the workshop, and the next crawl shows whether it landed.

## What changes here

- [library/registry.yml](library/registry.yml) lists the repositories this gallery reflects. Add one in a pull request. Public repositories only.
- [tools/](tools/) holds the crawler and its checks. To change an exhibit, change a rule here and rerun the crawler.
- The docs: this README, [AGENTS.md](AGENTS.md), and [library/README.md](library/README.md).

[tools/check.py](tools/check.py) enforces this on every pull request. Each exhibit must match what the crawler wrote, and nothing that looks like a design or a plan can be added.

## Run it

The tests and the check run offline. The crawler needs the [GitHub CLI](https://cli.github.com/), signed in, and only reads from GitHub.

```sh
python3 -m unittest discover -s tools
python3 tools/check.py
python3 tools/crawl.py
```

The [Gallery workflow](.github/workflows/gallery.yml) runs the tests and the check on every pull request, and crawls without committing to show that the crawler still works. Every Monday, it crawls again and commits the exhibits if reality changed. You can also start it from the Actions tab.
