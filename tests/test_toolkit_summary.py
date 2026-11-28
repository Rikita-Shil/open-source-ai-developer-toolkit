import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "scripts"
    / "toolkit-summary.py"
)


class TestToolkitSummary(unittest.TestCase):

    def run_script(self, *args):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            skills = root / "skills"

            for category, module in [
                ("backend", "api-tool"),
                ("security", "security-tool"),
            ]:
                module_dir = skills / category / module
                module_dir.mkdir(parents=True)
                (module_dir / "SKILL.md").write_text(
                    "# Example Skill\n",
                    encoding="utf-8",
                )

            return subprocess.run(
                ["python3", str(SCRIPT), *args],
                cwd=root,
                capture_output=True,
                text=True,
            )

    def test_default_summary(self):
        result = self.run_script()

        self.assertEqual(result.returncode, 0)
        self.assertIn("Modules: 2", result.stdout)
        self.assertIn("Categories: 2", result.stdout)
        self.assertIn("Backend", result.stdout)
        self.assertIn("Security", result.stdout)

    def test_count_only(self):
        result = self.run_script("--count-only")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "2")

    def test_categories_only(self):
        result = self.run_script("--categories-only")

        self.assertEqual(result.returncode, 0)
        self.assertIn("Backend", result.stdout)
        self.assertIn("Security", result.stdout)
        self.assertNotIn("Modules:", result.stdout)

    def test_help(self):
        result = self.run_script("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("Usage:", result.stdout)

    def test_unknown_option_fails(self):
        result = self.run_script("--invalid")

        self.assertEqual(result.returncode, 1)
        self.assertIn("unknown option", result.stdout.lower())


if __name__ == "__main__":
    unittest.main()
