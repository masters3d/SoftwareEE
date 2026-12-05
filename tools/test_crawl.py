import unittest

import crawl


def change(title, body="", files=(), labels=()):
    return {"title": title, "body": body, "files": list(files), "labels": list(labels)}


def commit(oid, checks=None):
    return {"oid": oid, "url": f"https://github.com/o/r/commit/{oid}", "committedDate": "2023-03-03T00:00:00Z",
            "statusCheckRollup": checks and {"state": checks}}


def deployment(state, oid, created="2026-12-01T00:00:00Z"):
    return {"environment": "github-pages", "createdAt": created, "state": state, "ref": {"name": "main"},
            "latestStatus": None, "commit": commit(oid)}


def release(tag, prerelease=False, draft=False):
    return {"tagName": tag, "url": f"https://github.com/o/r/releases/tag/{tag}", "isDraft": draft,
            "isPrerelease": prerelease, "publishedAt": "2023-03-03T00:00:00Z", "tagCommit": commit(tag)}


class ClassifyTest(unittest.TestCase):
    def mode(self, *args, **kwargs):
        return crawl.classify(change(*args, **kwargs))[0]

    def test_reference_line_wins_and_is_traced(self):
        self.assertEqual(
            crawl.classify(change("fix: typo", body="Renews: SEE-0001", files=["designs/a.md"])),
            ("Renew", "`Renews: SEE-0001`", True),
        )
        self.assertEqual(
            crawl.classify(change("Move a page", body="Implements: <https://github.com/o/r/issues/7>")),
            ("Drive", "`Implements: https://github.com/o/r/issues/7`", True),
        )

    def test_reference_lines_inside_comments_are_ignored(self):
        self.assertEqual(self.mode("Add a page", body="<!--\nProposes: SEE-0002\n-->"), "Drive")

    def test_design_documents_are_search_even_when_typed_feat(self):
        self.assertEqual(self.mode("feat: generate spec", files=["specs/x/VISION.md", "plans/ROADMAP.md"]), "Search")
        self.assertIsNone(crawl.SEARCH_PATH.search("docs/explanation.md"))

    def test_conventional_type(self):
        self.assertEqual(self.mode("refactor(core): split module", files=["src/a.py"]), "Renew")

    def test_maintenance_files_are_renew(self):
        self.assertEqual(self.mode("Node 24 actions", files=[".github/workflows/ci.yml", "package-lock.json"]), "Renew")

    def test_first_keyword_wins_in_any_word_form(self):
        self.assertEqual(self.mode("Planned the next posts, then added two"), "Search")
        self.assertEqual(self.mode("Re-categorizing posts"), "Renew")
        self.assertEqual(self.mode("Addressing PR comments"), "Renew")
        self.assertIsNone(self.mode("[blog] worklogs"))


class WhoTest(unittest.TestCase):
    def test_who(self):
        self.assertEqual(crawl.who("github-actions[bot]", [], "masters3d"), "agent")
        self.assertEqual(crawl.who("masters3d", ["Copilot"], "masters3d"), "paired")
        self.assertEqual(crawl.who("Masters3d", [], "masters3d"), "owner")
        self.assertEqual(crawl.who("someone", ["Copilot"], "masters3d"), "other")


class ReleasedTest(unittest.TestCase):
    def test_the_live_deployment_wins_even_after_a_failed_one(self):
        found = crawl.released([deployment("FAILURE", "new", "2026-12-02T00:00:00Z"), deployment("ACTIVE", "live")],
                               release("v1"), [], [])
        self.assertEqual((found["channel"], found["commit"]["oid"]), ("deployment", "live"))

    def test_a_release_then_a_prerelease_then_a_tag(self):
        prereleases = [release("v3", prerelease=True, draft=True), release("v2", prerelease=True)]
        self.assertEqual(crawl.released([], release("v1"), prereleases, [])["name"], "v1")
        self.assertEqual(crawl.released([deployment("INACTIVE", "old")], None, prereleases, [])["name"], "v2")
        annotated = {"name": "t1", "target": {"target": commit("tagged")}}
        self.assertEqual(crawl.released([], None, [], [annotated])["commit"]["oid"], "tagged")
        self.assertIsNone(crawl.released([], None, [], [{"name": "tree", "target": {"target": {}}}]))


class FindingsTest(unittest.TestCase):
    def state(self, gap, released_checks=None, head_checks="SUCCESS", source="main"):
        found = {"channel": "deployment", "ref": source, "commit": commit("r", released_checks)}
        return {"branch": "main", "head": commit("h", head_checks), "released": found, "gap": gap, "failed": None}

    def test_what_is_released_and_on_the_branch_needs_nothing(self):
        self.assertEqual(crawl.findings(self.state({"ahead_by": 0, "behind_by": 0, "chain": [], "complete": True})), [])

    def test_drift_and_failing_checks_are_found(self):
        gap = {"ahead_by": 6, "behind_by": 3, "chain": [{}], "complete": True, "oldest": "2026-12-05T09:00:00Z"}
        self.assertEqual(crawl.findings(self.state(gap, released_checks="ERROR", head_checks="FAILURE", source="v1")), [
            "1 change on `main` has waited for a release since 2026-12-05.",
            "What's released isn't on `main`: it has 3 commits that `main` doesn't. It was published from `v1`.",
            "Checks fail on what's released.",
            "Checks fail on `main`.",
        ])

    def test_a_chain_cut_short_by_the_api_says_at_least(self):
        gap = {"ahead_by": 900, "behind_by": 0, "chain": [{}] * 250, "complete": False, "oldest": None}
        self.assertEqual(crawl.findings(self.state(gap)), ["At least 250 changes on `main` are waiting for a release."])


class UnreleasedTest(unittest.TestCase):
    def test_the_first_parent_chain_is_named_by_pull_request(self):
        def listed(oid, parents, message):
            return {"oid": oid, "parents": parents, "message": message, "url": f"https://github.com/o/r/commit/{oid}"}

        commits = [listed("a", ["0"], "fix: typo (#5)"), listed("b", ["a"], "WIP on a branch"),
                   listed("c", ["a", "b"], "Merge pull request #7 from o/swift\n\nConvert to a Swift package")]
        chain = crawl.first_parent({c["oid"]: c for c in commits}, "c", lambda c: c["parents"][0])
        self.assertEqual([crawl.named("https://github.com/o/r", c)[0] for c in chain], ["#7", "#5"])
        self.assertEqual(crawl.named("https://github.com/o/r", chain[0])[1:],
                         ("https://github.com/o/r/pull/7", "Convert to a Swift package"))


class RegistryAndStampTest(unittest.TestCase):
    def test_registry_entries_are_owner_name_pairs_listed_once(self):
        self.assertEqual(crawl.parse_registry("repos:\n  - repo: o/a  # note\n  - repo: o/b\n"), ["o/a", "o/b"])
        for text in ("repos:\n  - repo: o/a\n  - repo: O/A\n", "  - repo: https://github.com/o/a\n", "repos: []\n"):
            with self.assertRaises(ValueError):
                crawl.parse_registry(text)

    def test_a_stamp_shows_hand_edits(self):
        text = crawl.stamp("# State\n\nA fact.\n")
        self.assertTrue(crawl.stamped(text))
        self.assertTrue(crawl.stamped(text.replace("\n", "\r\n")))
        self.assertFalse(crawl.stamped(text.replace("fact", "wish")))
        self.assertFalse(crawl.stamped("# State\n"))


if __name__ == "__main__":
    unittest.main()
