# Contributing

Thanks for helping. Bug reports and suggestions are welcome as [issues](https://github.com/asimonchyk/monch-prepare-public-repo/issues). Report security problems privately, as [SECURITY.md](SECURITY.md) describes.

## What's where

| Path | What it is |
| --- | --- |
| `skills/prepare-public-repo/SKILL.md` | The skill: the steps Claude follows |
| `skills/prepare-public-repo/templates/` | Files the skill copies into a repo, with `{{PLACEHOLDERS}}` and `<instructions>` |
| `skills/prepare-public-repo/templates/github/validate.py` | The manifest validator copied into plugin repos |
| `.claude-plugin/` | This plugin's manifest and marketplace |
| `.github/scripts/validate.py` | The same validator, run on this repo |
| `tests/` | Tests for the validator |

## Test locally

1. Clone the repo, then in Claude Code run `/plugin marketplace add ./path/to/clone` and `/plugin install monch-prepare-public-repo@monch-prepare-public-repo`.
2. Try the skill on a scratch copy of a real repository, not on the original.
3. Run the checks:

   ```
   python3 .github/scripts/validate.py
   python3 -m unittest discover -s tests
   claude plugin validate .
   ```

If you change `templates/github/validate.py`, copy it to `.github/scripts/validate.py` too. A test checks that the two files are the same.

## Changelog

Add a line under **Unreleased** in [CHANGELOG.md](CHANGELOG.md) for every change users will notice.

## Releasing

1. Bump `version` in `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`.
2. Move the **Unreleased** entries into a new version section with the date, and update the links at the bottom.
3. Commit, tag `v<version>` and push the tag. CI checks that the tag matches the version.
