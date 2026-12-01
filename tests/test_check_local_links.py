import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "scripts"
    / "check-local-links.py"
)


class TestLocalLinkChecker(unittest.TestCase):

    def run_checker(self, content, extra_files=None):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            skill = root / "skills" / "backend" / "example"
            skill.mkdir(parents=True)

            (skill / "SKILL.md").write_text(
                content,
                encoding="utf-8",
            )

            for relative_path, file_content in (extra_files or {}).items():
                target = skill / relative_path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(file_content, encoding="utf-8")

            return subprocess.run(
                ["python3", str(SCRIPT)],
                cwd=root,
                capture_output=True,
                text=True,
            )

    def test_valid_relative_link_passes(self):
        result = self.run_checker(
            "[Guide](guide.md)",
            {"guide.md": "# Guide"},
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("All local links are valid", result.stdout)

    def test_broken_relative_link_fails(self):
        result = self.run_checker("[Missing](missing.md)")

        self.assertEqual(result.returncode, 1)
        self.assertIn("broken link", result.stdout)

    def test_external_links_are_ignored(self):
        result = self.run_checker(
            "[Website](https://example.com) "
            "[Email](mailto:test@example.com)"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("Local links checked: 0", result.stdout)

    def test_anchor_links_are_ignored(self):
        result = self.run_checker("[Section](#section)")

        self.assertEqual(result.returncode, 0)
        self.assertIn("Local links checked: 0", result.stdout)

    def test_nested_relative_link_passes(self):
        result = self.run_checker(
            "[Guide](docs/guide.md)",
            {"docs/guide.md": "# Guide"},
        )

        self.assertEqual(result.returncode, 0)

    def test_multiple_broken_links_are_reported(self):
        result = self.run_checker(
            "[One](one.md) [Two](two.md)"
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn("Broken links found: 2", result.stdout)


if __name__ == "__main__":
    unittest.main()
