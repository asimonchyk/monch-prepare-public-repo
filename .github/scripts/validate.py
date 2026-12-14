"""Check that a Claude Code plugin's manifests, hooks, skills and changelog are consistent.

Usage: python .github/scripts/validate.py [tag]
Pass the git tag (for example v1.2.0) on tag builds to check it matches the version.
Checks for hooks/hooks.json run only when that file exists.
"""
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
errors = []


def load(rel, required=True):
    path = root / rel
    if not path.is_file():
        if required:
            errors.append(f"{rel}: missing")
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        errors.append(f"{rel}: {e}")
        return {}


plugin = load(".claude-plugin/plugin.json")
market = load(".claude-plugin/marketplace.json")
hooks = load("hooks/hooks.json", required=False)

name = plugin.get("name", "")
if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
    errors.append(f"plugin.json name must be kebab-case: {name!r}")

version = plugin.get("version", "")
if not re.fullmatch(r"\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?", version):
    errors.append(f"plugin.json version is not semver: {version!r}")

entry = next((p for p in market.get("plugins", []) if p.get("name") == name), None)
if entry is None:
    errors.append(f"marketplace.json has no entry named {name!r}")
else:
    for key in ("version", "description"):
        if key in entry and entry.get(key) != plugin.get(key):
            errors.append(f"{key} differs between plugin.json and marketplace.json")

icon = plugin.get("icon")
if icon and not (root / icon).is_file():
    errors.append(f"icon not found: {icon}")

changelog = root / "CHANGELOG.md"
if not changelog.is_file() or f"## [{version}]" not in changelog.read_text(encoding="utf-8"):
    errors.append(f"CHANGELOG.md has no section for {version}")

for groups in hooks.get("hooks", {}).values():
    for group in groups:
        for h in group.get("hooks", []):
            for script in re.findall(r"\}\"?/(\S+?\.(?:py|sh|js|mjs|cjs|ts))", h.get("command", "")):
                if not (root / script).is_file():
                    errors.append(f"hooks.json: script not found: {script}")

for skill in sorted((root / "skills").glob("*/SKILL.md")):
    text = skill.read_text(encoding="utf-8").replace("\r\n", "\n")
    rel = skill.relative_to(root)
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        errors.append(f"{rel}: missing frontmatter")
        continue
    fm = m.group(1)
    skill_name = re.search(r"^name:\s*['\"]?([^'\"\s]+)", fm, re.M)
    if not skill_name or skill_name.group(1) != skill.parent.name:
        errors.append(f"{rel}: name must match folder {skill.parent.name!r}")
    if not re.search(r"^description:\s*\S", fm, re.M):
        errors.append(f"{rel}: missing description")

# Add checks for the plugin's own data files (rule sets, config schemas) here.

tag = sys.argv[1] if len(sys.argv) > 1 else ""
if tag.startswith("v") and tag[1:] != version:
    errors.append(f"tag {tag} does not match version {version}")

for e in errors:
    print(f"::error::{e}")
if errors:
    sys.exit(1)
print(f"OK: {name} {version}")
