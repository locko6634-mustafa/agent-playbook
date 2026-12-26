import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
SKILLS = sorted((ROOT / "skills").glob("*/SKILL.md"))


class SkillFilesTest(unittest.TestCase):
    def test_frontmatter(self):
        self.assertEqual(len(SKILLS), 7)
        for path in SKILLS:
            with self.subTest(path.parent.name):
                head = path.read_text(encoding="utf-8").split("---\n")[1]
                fields = dict(line.split(": ", 1) for line in head.strip().splitlines())
                self.assertEqual(fields["name"], path.parent.name)
                self.assertLess(len(fields["description"]), 1024)

    def test_scripts_named_in_skills_exist(self):
        for path in SKILLS:
            for script in re.findall(r"\$\{CLAUDE_SKILL_DIR\}/([\w./-]+)", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / script).is_file(), f"{path.parent.name}: {script}")

    def test_relative_links_work(self):
        for path in [*ROOT.glob("*.md"), *ROOT.glob("docs/*.md")]:
            for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)#]+)", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / link).exists(), f"{path.name}: {link}")

    def test_both_readmes_cover_every_skill(self):
        for name in ("README.md", "README.tr.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for path in SKILLS:
                self.assertIn(f"skills/{path.parent.name}/SKILL.md", text, name)

    def test_both_readmes_picture_every_skill(self):
        for name, lang in (("README.md", "en"), ("README.tr.md", "tr")):
            text = (ROOT / name).read_text(encoding="utf-8")
            pictures = re.findall(r'<img src="([^"]+)"', text)
            for picture in pictures:
                self.assertTrue((ROOT / picture).is_file(), f"{name}: {picture}")
            for path in SKILLS:
                self.assertIn(f"docs/images/skills/{lang}/{path.parent.name}.svg", pictures, name)

    def test_manifests(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], market["plugins"][0]["name"])


if __name__ == "__main__":
    unittest.main()
