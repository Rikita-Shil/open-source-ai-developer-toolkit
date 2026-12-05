import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "scripts"
    / "check-markdown-headings.py"
)


class TestMarkdownHeadingChecker(unittest.TestCase):

    def run_checker(self, content):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            module = root / "skills" / "backend" / "example"
            module.mkdir(parents=True)

            (module / "SKILL.md").write_text(
                content,
                encoding="utf-8",
            )

            return subprocess.run(
                ["python3", str(SCRIPT)],
                cwd=root,
                capture_output=True,
                text=True,
            )

    def test_valid_heading_structure(self):
        result = self.run_checker(
            "# Main\n\n## Section\n\n### Subsection\n"
        )
        self.assertEqual(result.returncode, 0)

    def test_missing_h1_fails(self):
        result = self.run_checker("## Section\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing H1", result.stdout)

    def test_multiple_h1_headings_fail(self):
        result = self.run_checker("# First\n\n# Second\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("multiple H1", result.stdout)

    def test_skipped_heading_level_fails(self):
        result = self.run_checker("# Main\n\n### Subsection\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("heading level skipped", result.stdout)

    def test_empty_heading_fails(self):
        result = self.run_checker("# Main\n\n##   \n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("empty heading", result.stdout)

    def test_code_block_headings_are_ignored(self):
        result = self.run_checker(
            "# Main\n\n"
            "```markdown\n"
            "# This is code, not a heading\n"
            "```\n"
        )
        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
