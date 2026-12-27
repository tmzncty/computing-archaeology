"""A valid link checker cannot detect an article that nobody linked to."""

from pathlib import Path
import unittest

from tools.check_internal_links import find_link_targets
from tools.run_experiments import discover_experiments


ROOT = Path(__file__).resolve().parents[1]


class ResearchTreeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = (ROOT / "INDEX.md").read_text(encoding="utf-8")
        cls.targets = {link.partition("#")[0].rstrip("/") for link in find_link_targets(cls.index)}

    def check_group(self, paths, label):
        expected = {p.relative_to(ROOT).as_posix() for p in paths}
        self.assertFalse(expected - self.targets, f"Missing from INDEX.md: {sorted(expected - self.targets)}")
        self.assertRegex(self.index, rf"\b{len(expected)} {label}\b")

    def test_studies_and_sources(self):
        docs = ROOT / "docs"
        articles = [p for p in docs.rglob("*.md")
                    if p.relative_to(docs).parts[0] not in {"references", "methodology"}
                    and p.name != "README.md" and not p.name.startswith("ACKNOWLEDGEMENTS")]
        self.check_group(articles, "articles")
        self.check_group((ROOT / "case-studies").rglob("*.md"), "case studies")
        self.check_group((docs / "references").rglob("*.md"), "source guides")

    def test_experiments_use_the_same_inventory_as_the_runner(self):
        self.check_group((p.parent for p in discover_experiments(ROOT)), "experiments")
