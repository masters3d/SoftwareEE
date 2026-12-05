#!/usr/bin/env python3
"""Keep the gallery a gallery. Runs offline; CI runs it on every pull request and push.

- library/ holds its README, the registry, and exhibits exactly as tools/crawl.py
  wrote them: each exhibit's digest must match its content.
- No file looks like workshop material. Designs, plans, proposals, and other work
  in progress belong in the workshop (see README.md).
- The registry lists each owner/name once.

    python3 tools/check.py
"""

import subprocess
import sys

import crawl

README, REGISTRY = "library/README.md", "library/registry.yml"


def problems(paths, read):
    """Yield one message per broken rule. paths are the repository's files; read(path) returns a file's text."""
    for path in paths:
        if crawl.SEARCH_PATH.search(path.lower()):
            yield f"{path}: looks like workshop material. Designs, plans, and proposals belong in the workshop."
        elif path.startswith("library/") and path not in (README, REGISTRY) and not crawl.stamped(read(path) or ""):
            yield (f"{path}: isn't an exhibit as tools/crawl.py wrote it. Change the crawler or the registry "
                   "and rerun it, instead of editing the exhibit.")
    try:
        crawl.parse_registry(read(REGISTRY) or "")
    except (OSError, ValueError) as error:
        yield f"{REGISTRY}: {error}"


def main():
    listed = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                            cwd=crawl.ROOT, capture_output=True, text=True, check=True).stdout
    paths = sorted({path for path in listed.split("\0") if path and (crawl.ROOT / path).is_file()})
    found = list(problems(paths, lambda path: (crawl.ROOT / path).read_text(encoding="utf-8", errors="replace")))
    for problem in found:
        print(problem, file=sys.stderr)
    print(f"{len(found)} problems." if found else f"The gallery is in order: {len(paths)} files checked.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
