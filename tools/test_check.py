import unittest

import check
import crawl

REGISTRY = "repos:\n  - repo: masters3d/SoftwareEE\n"


class ProblemsTest(unittest.TestCase):
    def problems(self, files):
        return [problem.split(":")[0] for problem in check.problems(files, files.get)]

    def test_a_gallery_passes(self):
        self.assertEqual(self.problems({
            "README.md": "", "tools/crawl.py": "", "library/README.md": "", "library/registry.yml": REGISTRY,
            "library/state.md": crawl.stamp("# State of the world\n"),
        }), [])

    def test_workshop_material_edited_exhibits_and_a_bad_registry_fail(self):
        self.assertEqual(self.problems({
            "designs/SEE-0002.md": "", "docs/ROADMAP.md": "", "library/registry.yml": REGISTRY + REGISTRY,
            "library/state.md": crawl.stamp("# State of the world\n").replace("world", "plan"),
            "library/notes.md": "# Notes\n",
        }), ["designs/SEE-0002.md", "docs/ROADMAP.md", "library/state.md", "library/notes.md", "library/registry.yml"])


if __name__ == "__main__":
    unittest.main()
