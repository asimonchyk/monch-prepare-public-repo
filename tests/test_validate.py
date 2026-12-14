"""Tests for the plugin validator template and its copy in .github/scripts."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "skills" / "prepare-public-repo" / "templates" / "github" / "validate.py"
COPY = ROOT / ".github" / "scripts" / "validate.py"


class ValidatorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / ".claude-plugin").mkdir()
        (self.tmp / ".github" / "scripts").mkdir(parents=True)
        shutil.copy(TEMPLATE, self.tmp / ".github" / "scripts" / "validate.py")
        self.plugin = {"name": "demo-plugin", "version": "1.2.3", "description": "Demo."}
        self.market = {
            "name": "demo-plugin",
            "plugins": [{"name": "demo-plugin", "source": "./", "version": "1.2.3", "description": "Demo."}],
        }
        self.write_manifests()
        (self.tmp / "CHANGELOG.md").write_text("# Changelog\n\n## [1.2.3] - 2026-01-01\n")
        self.add_skill("demo", "---\nname: demo\ndescription: A demo skill.\n---\n\nBody.\n")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write_manifests(self):
        (self.tmp / ".claude-plugin" / "plugin.json").write_text(json.dumps(self.plugin))
        (self.tmp / ".claude-plugin" / "marketplace.json").write_text(json.dumps(self.market))

    def add_skill(self, folder, text):
        path = self.tmp / "skills" / folder
        path.mkdir(parents=True, exist_ok=True)
        (path / "SKILL.md").write_text(text)

    def run_validator(self, *args):
        return subprocess.run(
            [sys.executable, str(self.tmp / ".github" / "scripts" / "validate.py"), *args],
            capture_output=True,
            text=True,
        )

    def assertFails(self, message, *args):
        result = self.run_validator(*args)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(message, result.stdout)

    def test_valid_plugin_passes(self):
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("OK: demo-plugin 1.2.3", result.stdout)

    def test_matching_tag_passes(self):
        self.assertEqual(self.run_validator("v1.2.3").returncode, 0)

    def test_wrong_tag_fails(self):
        self.assertFails("tag v1.2.4 does not match", "v1.2.4")

    def test_missing_marketplace_fails(self):
        (self.tmp / ".claude-plugin" / "marketplace.json").unlink()
        self.assertFails("marketplace.json: missing")

    def test_version_mismatch_fails(self):
        self.market["plugins"][0]["version"] = "1.0.0"
        self.write_manifests()
        self.assertFails("version differs")

    def test_bad_name_fails(self):
        self.plugin["name"] = "Demo Plugin"
        self.write_manifests()
        self.assertFails("kebab-case")

    def test_bad_version_fails(self):
        self.plugin["version"] = "1.2"
        self.market["plugins"][0]["version"] = "1.2"
        self.write_manifests()
        self.assertFails("not semver")

    def test_missing_changelog_section_fails(self):
        (self.tmp / "CHANGELOG.md").write_text("# Changelog\n")
        self.assertFails("CHANGELOG.md has no section for 1.2.3")

    def test_missing_icon_fails(self):
        self.plugin["icon"] = "assets/icon.png"
        self.write_manifests()
        self.assertFails("icon not found")

    def test_missing_hook_script_fails(self):
        (self.tmp / "hooks").mkdir()
        hook = {"type": "command", "command": 'python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py"'}
        (self.tmp / "hooks" / "hooks.json").write_text(
            json.dumps({"hooks": {"PreToolUse": [{"hooks": [hook]}]}})
        )
        self.assertFails("script not found: scripts/check.py")
        (self.tmp / "scripts").mkdir()
        (self.tmp / "scripts" / "check.py").write_text("")
        self.assertEqual(self.run_validator().returncode, 0)

    def test_skill_name_must_match_folder(self):
        self.add_skill("other", "---\nname: demo\ndescription: x\n---\n")
        self.assertFails("name must match folder 'other'")

    def test_skill_needs_description(self):
        self.add_skill("demo", "---\nname: demo\n---\n")
        self.assertFails("missing description")

    def test_skill_with_crlf_and_quotes_passes(self):
        self.add_skill("demo", '---\r\nname: "demo"\r\ndescription: x\r\n---\r\n')
        self.assertEqual(self.run_validator().returncode, 0)


class RepoTest(unittest.TestCase):
    def test_copy_matches_template(self):
        self.assertEqual(COPY.read_text(), TEMPLATE.read_text())

    def test_this_repo_is_valid(self):
        result = subprocess.run([sys.executable, str(COPY)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main()
