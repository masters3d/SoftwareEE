import unittest

import crawl


def change(title, body="", files=(), labels=()):
    return {"title": title, "body": body, "files": list(files), "labels": list(labels)}


class ClassifyTest(unittest.TestCase):
    def mode(self, *args, **kwargs):
        return crawl.classify(change(*args, **kwargs))[0]

    def test_reference_line_wins_and_is_traced(self):
        self.assertEqual(
            crawl.classify(change("fix: typo", body="Renews: SEE-0001", files=["designs/a.md"])),
            ("Renew", "`Renews: SEE-0001`", True),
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


if __name__ == "__main__":
    unittest.main()
