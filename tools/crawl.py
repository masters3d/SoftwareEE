#!/usr/bin/env python3
"""Sort recent changes in the Library's repositories into Search, Drive, and Renew.

Reads library/registry.yml, reads each repository's default-branch history and
pull requests through the gh CLI, and writes library/loop.md. It only reads from
GitHub. SEE-0001 (designs/SEE-0001-design-process.md) defines the modes.

    python3 tools/crawl.py [--days 365] [--out library/loop.md]
"""

import argparse
import concurrent.futures
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODES = ("Search", "Drive", "Renew")
LETTERS = {"Search": "S", "Drive": "D", "Renew": "R", None: "·"}
LOOP_WIDTH = 40

REFERENCE = re.compile(r"^(Proposes|Implements|Renews): (SEE-\d{4,})", re.M)
REFERENCE_MODES = {"Proposes": "Search", "Implements": "Drive", "Renews": "Renew"}
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
MODE_LABELS = {"mode:search": "Search", "mode:drive": "Drive", "mode:renew": "Renew"}

TYPES = {
    "Search": "design plan spec rfc research proposal explore spike",
    "Drive": "feat feature",
    "Renew": "fix bugfix hotfix refactor chore perf revert style test tests ci build deps lint",
}
WORDS = {
    "Search": "plan design spec propose proposal research explore investigate idea vision "
    "roadmap rfc outline brainstorm draft mine study survey prototype spike analyze evaluate",
    "Drive": "add implement create build introduce support new enable initial wire integrate "
    "publish post write launch ship setup schedule extend expand allow generate release deploy "
    "complete finish",
    "Renew": "fix bug update upgrade bump refactor clean cleanup tidy remove delete drop rename "
    "revert sync deprecate migrate lint format typo correct restore align refresh rework improve "
    "tweak adjust polish retire consolidate reorder recategorize simplify harden validate verify "
    "check test audit clarify address resolve replace rewrite port convert keep use require pin "
    "move split merge reorganize revive",
}
TYPE_MODES = {t: mode for mode, words in TYPES.items() for t in words.split()}
WORD_MODES = {w: mode for mode, words in WORDS.items() for w in words.split()}
assert len(WORD_MODES) == sum(len(w.split()) for w in WORDS.values()), "a word is in two modes"

# Paths are lowercased before matching.
SEARCH_PATH = re.compile(
    r"(^|/)(plans?|designs?|specs?|rfcs?|research|proposals?|adrs?|decisions)/"
    r"|(^|/|[-_.])(vision|design|plan|proposal|rfc|roadmap|spec)s?([-_.][^/]*)?\.md$"
)
RENEW_PATH = re.compile(
    r"^\.github/(workflows/|dependabot\.ya?ml$)"
    r"|(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|cargo\.lock|go\.sum|gemfile\.lock"
    r"|poetry\.lock|flake\.lock|package\.resolved)$"
    r"|(^|/)(tests?|__tests__|[a-z]+tests)/"
    r"|[._-](test|spec)\.[a-z]+$"
    r"|(^|/)\.(markdownlint[^/]*|prettier[^/]*|editorconfig|eslint[^/]*|gitignore|gitattributes)$"
)
CONVENTIONAL = re.compile(r"^(\w+)(?:\([^)]*\))?!?:\s")
TITLE_NOISE = re.compile(r"^\s*(\[wip\]|wip:|draft:)\s*|\s*\(#\d+\)\s*$", re.I)
AGENTS = {"copilot", "claude", "codex", "devin", "jules", "copilot-swe-agent", "anthropic-code-agent"}

REPO_QUERY = """
query($owner: String!, $name: String!, $since: GitTimestamp!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    url description isPrivate
    defaultBranchRef { target { ... on Commit {
      oid
      tree { entries { name } }
      history(since: $since, first: 100, after: $cursor) {
        pageInfo { hasNextPage endCursor }
        nodes {
          oid url committedDate messageHeadline messageBody
          parents(first: 2) { nodes { oid } }
          authors(first: 10) { nodes { name email user { login } } }
        }
      }
    } } }
  }
}"""

PULLS_QUERY = """
query($owner: String!, $name: String!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(first: 50, after: $cursor, states: [OPEN, MERGED],
                 orderBy: {field: UPDATED_AT, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number title body url state isDraft updatedAt mergedAt
        author { __typename login }
        mergeCommit { oid }
        labels(first: 20) { nodes { name } }
        files(first: 100) { nodes { path } }
        commits(last: 30) { nodes { commit { authors(first: 10) { nodes { name email user { login } } } } } }
      }
    }
  }
}"""


def gh(*args):
    proc = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip())
    return json.loads(proc.stdout)


def graphql(query, **variables):
    args = ["api", "graphql", "-f", f"query={query}"]
    for key, value in variables.items():
        if value is not None:
            args += ["-f", f"{key}={value}"]
    return gh(*args)["data"]


def read_registry(path):
    repos = re.findall(r"^\s*-\s*repo:\s*(\S+)\s*$", path.read_text(), re.M)
    for repo in repos:
        if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9._-]+", repo):
            sys.exit(f"{path}: not an owner/name: {repo!r}")
    return repos


def identity(actor):
    return (actor.get("user") or {}).get("login") or actor.get("name") or actor.get("email") or "ghost"


def is_agent(name):
    name = name.lower()
    return name in AGENTS or name.endswith(("[bot]", "-agent", " agent"))


def who(author, coauthors, owner):
    if is_agent(author):
        return "agent"
    if author.lower() == owner.lower():
        return "paired" if any(is_agent(c) for c in coauthors) else "owner"
    return "other"


def stems(word):
    """Return the word and its likely base forms, in a fixed order: fixes -> fix, planned -> plan."""
    found = [word]
    for suffix, tail in (("ies", "y"), ("ied", "y"), ("ing", ""), ("ing", "e"), ("ed", ""),
                         ("ed", "e"), ("es", ""), ("s", ""), ("d", "")):
        base = word[: -len(suffix)]
        if word.endswith(suffix) and len(base) >= 2:
            found.append(base + tail)
            if not tail and len(base) >= 4 and base[-1] == base[-2] and base[-1] not in "aeiouls":
                found.append(base[:-1])
    return found


def keyword(title):
    for token in re.findall(r"[a-z]+(?:[-'][a-z]+)*", title.lower()):
        for candidate in [token.replace("-", ""), *token.split("-")]:
            for stem in stems(candidate):
                if stem in WORD_MODES:
                    return WORD_MODES[stem], token
    return None, None


def classify(change):
    """Return (mode, evidence, traced). The first rule that matches wins."""
    reference = REFERENCE.search(HTML_COMMENT.sub("", change["body"] or ""))
    if reference:
        verb, design = reference.groups()
        return REFERENCE_MODES[verb], f"`{verb}: {design}`", True
    for label in change["labels"]:
        if label in MODE_LABELS:
            return MODE_LABELS[label], f"label `{label}`", False
    files = [f.lower() for f in change["files"]]
    if files and all(SEARCH_PATH.search(f) for f in files):
        return "Search", "only design documents changed", False
    title = TITLE_NOISE.sub("", change["title"])
    conventional = CONVENTIONAL.match(title)
    if conventional and conventional.group(1).lower() in TYPE_MODES:
        return TYPE_MODES[conventional.group(1).lower()], f"type `{conventional.group(1)}:`", False
    if files and all(RENEW_PATH.search(f) for f in files):
        return "Renew", "only CI, tests, lockfiles, or lint settings changed", False
    mode, word = keyword(title)
    if mode:
        return mode, f'word "{word}"', False
    return None, "no rule matched", False


def changed_files(repo, commit):
    parents = commit["parents"]["nodes"]
    path = (f"repos/{repo}/compare/{parents[0]['oid']}...{commit['oid']}" if parents
            else f"repos/{repo}/commits/{commit['oid']}")
    return gh("api", path, "--jq", "[.files[]?.filename]")


def pull_change(pull, date):
    authors = {identity(a) for c in pull["commits"]["nodes"] for a in c["commit"]["authors"]["nodes"]}
    author = pull["author"] or {"__typename": "User", "login": "ghost"}
    # The API gives bot logins without the "[bot]" that commits carry.
    author = author["login"] + ("[bot]" if author["__typename"] == "Bot" else "")
    return {
        "ref": f"#{pull['number']}", "url": pull["url"], "date": pull["mergedAt"] or date,
        "title": pull["title"], "body": pull["body"], "draft": pull["isDraft"],
        "labels": [label["name"] for label in pull["labels"]["nodes"]],
        "files": [f["path"] for f in pull["files"]["nodes"]],
        "author": author, "coauthors": sorted(authors),
    }


def crawl(repo, since):
    owner, name = repo.split("/")
    since = since.strftime("%Y-%m-%dT%H:%M:%SZ")
    commits, cursor = {}, None
    while True:
        data = graphql(REPO_QUERY, owner=owner, name=name, since=since, cursor=cursor)["repository"]
        if data["isPrivate"]:
            raise RuntimeError("private repositories are not crawled into the public Library")
        head = (data["defaultBranchRef"] or {}).get("target")
        if not head:
            break
        history = head["history"]
        commits.update((c["oid"], c) for c in history["nodes"])
        if not history["pageInfo"]["hasNextPage"]:
            break
        cursor = history["pageInfo"]["endCursor"]

    pulls, cursor = [], None
    while True:
        page = graphql(PULLS_QUERY, owner=owner, name=name, cursor=cursor)["repository"]["pullRequests"]
        pulls += [p for p in page["nodes"] if p["updatedAt"] >= since]
        if not page["pageInfo"]["hasNextPage"] or page["nodes"][-1]["updatedAt"] < since:
            break
        cursor = page["pageInfo"]["endCursor"]

    # Only the first-parent chain of the default branch counts, so a merged PR's
    # own commits are not counted a second time.
    chain, oid = [], head["oid"] if head else None
    while oid in commits:
        chain.append(commits[oid])
        parents = commits[oid]["parents"]["nodes"]
        oid = parents[0]["oid"] if parents else None

    by_merge = {p["mergeCommit"]["oid"]: p for p in pulls if p["mergeCommit"]}
    by_number = {p["number"]: p for p in pulls}
    landed, direct = [], []
    for commit in chain:
        number = re.search(r"\(#(\d+)\)$|^Merge pull request #(\d+) ", commit["messageHeadline"])
        pull = by_merge.get(commit["oid"]) or (number and by_number.get(int(number.group(1) or number.group(2))))
        if pull and pull["state"] == "MERGED":
            landed.append(pull_change(pull, commit["committedDate"]))
        else:
            direct.append(commit)
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        for commit, files in zip(direct, pool.map(lambda c: changed_files(repo, c), direct)):
            authors = [identity(a) for a in commit["authors"]["nodes"]]
            landed.append({
                "ref": commit["oid"][:7], "url": commit["url"], "date": commit["committedDate"],
                "title": commit["messageHeadline"], "body": commit["messageBody"], "labels": [],
                "files": files, "author": authors[0] if authors else "ghost", "coauthors": authors[1:],
            })
    open_pulls = [pull_change(p, p["updatedAt"]) for p in pulls if p["state"] == "OPEN"]
    for change in landed + open_pulls:
        change["mode"], change["evidence"], change["traced"] = classify(change)
        change["who"] = who(change["author"], change["coauthors"], owner)
    entries = {e["name"].lower() for e in head["tree"]["entries"]} if head else set()
    return {
        "repo": repo, "url": data["url"], "description": data["description"] or "",
        "landed": sorted(landed, key=lambda c: c["date"]),
        "open": sorted(open_pulls, key=lambda c: int(c["ref"][1:])),
        "described": any(e.startswith("readme") for e in entries) and "agents.md" in entries,
    }


def level(result):
    """Crawlability level from SEE-0001. L3 needs the Phase 2 comparator."""
    if not result["described"]:
        return "L0"
    return "L2" if any(c["traced"] for c in result["landed"]) else "L1"


def cell(text, width=80):
    text = text if len(text) <= width else text[: width - 1] + "…"
    return text.replace("|", "\\|").replace("<", "&lt;")


def code(text):
    return f"`{text}`" if text else ""


def anchor(heading):
    return re.sub(r"[^a-z0-9 _-]", "", heading.lower()).replace(" ", "-")


def render(results, failures, now, days):
    lines = [
        "<!-- Generated by tools/crawl.py. Don't edit by hand: change the registry or the rules, then rerun. -->",
        "",
        "# The loop",
        "",
        f"How each repository in the [registry](registry.yml) moved through Search, Drive, and Renew in the "
        f"{days} days to {now:%Y-%m-%d}. Each change that landed on the default branch is one row, and so is "
        "each open pull request. [SEE-0001](../designs/SEE-0001-design-process.md) defines the modes. "
        "[How changes are sorted](#how-changes-are-sorted) lists the rules, and every row shows its evidence.",
        "",
    ]
    landed = [c for r in results for c in r["landed"]]
    slices = [(m or "Unsorted", sum(c["mode"] == m for c in landed)) for m in (*MODES, None)]
    lines += ["```mermaid", "pie showData", "  title Landed changes by mode"]
    lines += [f'  "{label}" : {count}' for label, count in slices if count]
    lines += ["```", ""]

    lines += [
        "| Repository | Level | Search | Drive | Renew | Unsorted | Traced | Owner · paired · agent "
        "| Loop, oldest to newest | Open PRs |",
        "|---|---|--:|--:|--:|--:|--:|---|---|---|",
    ]
    for r in results:
        counts = [sum(c["mode"] == m for c in r["landed"]) for m in (*MODES, None)]
        people = [sum(c["who"] == w for c in r["landed"]) for w in ("owner", "paired", "agent", "other")]
        loop = "".join(LETTERS[c["mode"]] for c in r["landed"])
        loop = "…" + loop[-LOOP_WIDTH:] if len(loop) > LOOP_WIDTH else loop
        open_loop = "".join(LETTERS[c["mode"]] for c in r["open"])
        lines.append(
            f"| [{r['repo']}](#{anchor(r['repo'])}) | {level(r)} | "
            + " | ".join(str(n) for n in counts)
            + f" | {sum(c['traced'] for c in r['landed'])} | "
            + " · ".join(str(n) for n in people[:3]) + (f" (+{people[3]} other)" if people[3] else "")
            + f" | {code(loop)} | {code(open_loop)} |"
        )
    lines += [
        "",
        "- **Level** is the [crawlability level](../designs/SEE-0001-design-process.md#crawlability-levels) "
        "read from the default branch. L3 needs the Phase 2 comparator, so it isn't reported yet.",
        "- **Traced** changes were sorted by a reference line, such as `Implements: SEE-0001`. "
        "All other sorting is inferred.",
        "- **Owner · paired · agent** says who wrote each change. Paired means the owner wrote it "
        "with an agent as co-author.",
        f"- **Loop** has one letter per landed change (the last {LOOP_WIDTH}), and **Open PRs** one per "
        "open pull request: S is Search, D is Drive, R is Renew, and · is unsorted.",
    ]
    if failures:
        lines += ["", f"{failures} registry entries could not be read. The crawler's error output says why."]

    for r in results:
        lines += ["", f"## {r['repo']}", ""]
        if r["description"]:
            lines += [cell(r["description"], 300), ""]
        if r["open"]:
            lines += ["Open pull requests:", "", "| PR | Mode | Who | Evidence |", "|---|---|---|---|"]
            lines += [
                f"| [{c['ref']}]({c['url']}) {cell(TITLE_NOISE.sub('', c['title']))}"
                f"{' (draft)' if c.get('draft') else ''} | {c['mode'] or '—'} | {c['who']} | {c['evidence']} |"
                for c in r["open"]
            ]
            lines.append("")
        lines += [
            "<details>",
            f"<summary>Landed changes ({len(r['landed'])})</summary>",
            "",
            "| Date | Change | Mode | Who | Evidence |",
            "|---|---|---|---|---|",
        ]
        lines += [
            f"| {c['date'][:10]} | [{c['ref']}]({c['url']}) {cell(TITLE_NOISE.sub('', c['title']))} | "
            f"{c['mode'] or '—'} | {c['who']} | {c['evidence']} |"
            for c in reversed(r["landed"])
        ]
        lines += ["", "</details>"]

    lines += [
        "",
        "## How changes are sorted",
        "",
        "Only the first-parent history of each default branch counts. A merged pull request is read as one "
        "change: its title, body, labels, files, and the authors of all its commits. A commit pushed straight "
        "to the default branch is read on its own. The first rule that matches decides the mode:",
        "",
        "1. A [reference line](../designs/SEE-0001-design-process.md#pr-reference-lines) in the body: "
        "`Proposes:` is Search, `Implements:` is Drive, and `Renews:` is Renew. These changes are traced.",
        "2. A `mode:search`, `mode:drive`, or `mode:renew` label.",
        "3. Search, if every changed file is a design document: under `plans/`, `designs/`, `specs/`, `rfcs/`, "
        "`research/`, `proposals/`, `adrs/`, or `decisions/`, or named like `VISION.md` or `ROADMAP.md`.",
        "4. A conventional commit type: " + "; ".join(
            f"{mode}: " + ", ".join(f"`{t}`" for t in TYPES[mode].split()) for mode in MODES) + ".",
        "5. Renew, if every changed file is CI, tests, a lockfile, or lint settings.",
        "6. The first keyword in the title:",
    ]
    lines += [f"   - {mode}: {', '.join(WORDS[mode].split())}" for mode in MODES]
    lines += ["7. Otherwise the change is unsorted.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--days", type=int, default=365, help="how far back to read (default 365)")
    parser.add_argument("--registry", type=Path, default=ROOT / "library" / "registry.yml")
    parser.add_argument("--out", type=Path, default=ROOT / "library" / "loop.md")
    args = parser.parse_args()

    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    since = now - dt.timedelta(days=args.days)
    repos = read_registry(args.registry)
    results, failures = [], 0
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for repo, future in zip(repos, [pool.submit(crawl, repo, since) for repo in repos]):
            try:
                results.append(future.result())
            except Exception as error:  # Report it and keep crawling the rest.
                print(f"{repo}: {error}", file=sys.stderr)
                failures += 1
    args.out.write_text(render(results, failures, now, args.days))
    print(f"Wrote {args.out}: {len(results)} repositories, "
          f"{sum(len(r['landed']) for r in results)} landed changes, "
          f"{sum(len(r['open']) for r in results)} open PRs.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
