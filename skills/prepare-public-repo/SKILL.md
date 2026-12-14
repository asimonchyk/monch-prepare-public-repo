---
name: prepare-public-repo
description: "Prepare a repository for public release on GitHub and, for Claude Code plugins, for a plugin marketplace and the Claude plugin directory: manifests, marketplace.json, README install section, LICENSE, PRIVACY/SECURITY/CONTRIBUTING/CODE_OF_CONDUCT/CHANGELOG, CI validation, issue and PR templates, tests, and a scan for private data. Use when the user asks to prepare, publish, open-source, release or make a repository public, or to get a plugin ready for the marketplace."
argument-hint: "[repository path]"
---

# Prepare a repository for public release

Work in the repository given in `$ARGUMENTS`, or the current directory. If the user has other repositories already prepared for release, ask for one and follow its conventions where this guide leaves a choice.

## 0. Owner details

Work these out before writing anything. Every template uses them.

| Placeholder | Meaning | Where to find it, in order |
| --- | --- | --- |
| `{{OWNER}}` | GitHub user or organization that will host the repo | `git remote get-url origin` (`git@github.com:<owner>/<repo>.git` or `https://github.com/<owner>/<repo>`), `repository` in an existing manifest |
| `{{REPO}}` | Repository name | the remote, else the folder name |
| `{{REPO_URL}}` | `https://github.com/{{OWNER}}/{{REPO}}` | derived |
| `{{AUTHOR}}` | Name to credit | existing `LICENSE` copyright line, `author.name` in `plugin.json` or `package.json`, `git config user.name` |
| `{{AUTHOR_URL}}` | Author's profile link | existing manifests, else `https://github.com/{{OWNER}}` |
| `{{LICENSE}}` | SPDX license id | existing `LICENSE` file or manifest |
| `{{DISPLAY_NAME}}` | Human-readable project name | README title, `plugin.json` `displayName` |
| `{{VERSION}}` | Current version | `plugin.json` or the project's own manifest |
| `{{DATE}}`, `{{YEAR}}` | Today, `YYYY-MM-DD` and `YYYY` | system date |

If there is no remote yet, or the owner, author or license can't be found, ask the user in one question instead of guessing. Suggest MIT when no license exists, but let the user choose.

Never write an email address into any file unless it was already in the repo and the user wants it kept. Never copy `git config user.email` into a file.

## 1. Survey first, change nothing yet

- List every file (`find . -path ./.git -prune -o -type f -print`), then read `git remote -v`, `git status --ignored --short` and the recent log.
- Read the manifests, README, hooks, scripts, MCP server config (`.mcp.json`) and every `SKILL.md`, command and agent file.
- Work out what kind of repo this is:
  - **Claude Code plugin**: has `.claude-plugin/plugin.json`. Do every step below.
  - **Standalone skill**: a `SKILL.md` at the root or under `skills/` but no plugin manifest. Ask whether to package it as a plugin (then do every step, with the skill under `skills/<name>/SKILL.md`) or publish it as a plain repo.
  - **Other project** (app, library, CLI): skip steps 2 to 4 and the plugin parts of 6 and 7. Do the rest, and use the project's own manifest (`package.json`, `pyproject.toml`, `Cargo.toml`, ...) for version and links.
- Compare every URL in the manifests and README with the real remote. Links to a different repo, monorepo paths such as `/tree/main/plugins/<name>`, and links to files that don't exist are the most common problems. Report them.
- Look for folders that tools created and that must not be published (for example `.github/modernize/` from a VS Code extension, `.vscode/`, `.idea/`, `__pycache__/`, `node_modules/`, build output, local `.env` files). Check whether git already ignores them.
- If scripts, hooks or skills contain logic, read it. Note any wording in the skills that points at something that doesn't exist, or at the author's own machine, accounts, projects or colleagues.

If the layout clearly differs from what this guide expects (for example, the plugin is meant to ship from a shared monorepo marketplace), ask the user which way to go before restructuring.

## 2. Plugin manifest (`.claude-plugin/plugin.json`)

Keep the existing name, version, description and keywords. Make sure it has:

- `author`: `{"name": "{{AUTHOR}}", "url": "{{AUTHOR_URL}}"}`
- `homepage` and `repository`: `{{REPO_URL}}`
- `license`: `{{LICENSE}}`
- `supportUrl`: `{{REPO_URL}}/issues`
- `documentationUrl`: `{{REPO_URL}}#readme` (optional)
- `privacyPolicyUrl`: `{{REPO_URL}}/blob/main/PRIVACY.md` (when PRIVACY.md exists)
- `icon`: a path that exists (512×512 PNG), if the plugin has an icon
- `network`: `{"hosts": [...]}` listing every host the plugin's hooks, scripts or MCP servers contact; `[]` if none

If the default branch isn't `main`, use the real one in every `blob/` link.

## 3. Marketplace (`.claude-plugin/marketplace.json`)

By default the repo is its own marketplace, with `source: "./"`. Start from [templates/marketplace.json](templates/marketplace.json).

- Marketplace `name`: the repo name, so it doesn't clash with the owner's other marketplaces. If the owner already runs a shared marketplace that should list this plugin, ask whether to add it there instead.
- The plugin entry's `version`, `description` and `keywords` must match `plugin.json`.
- `category`: pick the closest one, for example `development` for coding plugins and `productivity` for writing and other plugins.

## 4. Validate with Claude Code

Run `claude plugin validate .`. Fix every error and warning. "Hosts not read for ..." is only information. Run it again at the end. If the `claude` CLI isn't available, say so and rely on step 8.

## 5. Repository files

Create or update each of these from [templates/](templates/), replacing every placeholder from step 0. Text in `<angle brackets>` in a template is an instruction: replace it with what the repo really contains. Keep any existing file's content and only fill gaps.

| File | Notes |
| --- | --- |
| `README.md` | Keep the author's text. Fix the links. For a plugin, the **Install** section offers the plugin directory first (once listed), then `/plugin marketplace add {{OWNER}}/{{REPO}}` and `/plugin install <plugin name>@<marketplace name>`. List what runs on the user's machine (hooks, scripts, MCP servers, network). Link PRIVACY, SECURITY, CONTRIBUTING and LICENSE with relative links. |
| `LICENSE` | The full standard text of `{{LICENSE}}`, copyright `{{YEAR}} {{AUTHOR}}`. Add it if missing; don't change an existing one. |
| `PRIVACY.md` | Say exactly what is collected and sent, and where. For local-only plugins: nothing. |
| `SECURITY.md` | Describe what code runs. Report through `{{REPO_URL}}/security/advisories/new`. Only the latest release is supported. |
| `CONTRIBUTING.md` | How to report, a table of what's where, how to test locally (for plugins: `/plugin marketplace add ./path/to/clone`), the changelog rule, the release steps. |
| `CODE_OF_CONDUCT.md` | Contributor Covenant 2.1 short form ([template](templates/CODE_OF_CONDUCT.md)). |
| `CHANGELOG.md` | Keep a Changelog. Add a section for the current version with today's date, and compare/tag links. |
| `.editorconfig`, `.gitattributes`, `.gitignore` | From the templates (`templates/gitignore` becomes `.gitignore`). Merge with existing files; don't replace them. Add ignore lines for the project's language and for any tool folders found in step 1. |
| `docs/` | Add a page for any format the README promises but the repo doesn't document (for example a config or rules file format). Write it from the code, not from memory. |

## 6. GitHub folder

From [templates/github/](templates/github/):

- `.github/workflows/validate.yml`: for plugins, runs `.github/scripts/validate.py`, and runs `tests/` when they exist. Set the Python matrix to the oldest version the scripts support plus a current one. For other projects, replace the steps with the project's own build, lint and test commands.
- `.github/scripts/validate.py` (plugins only): copy [templates/github/validate.py](templates/github/validate.py). It checks the manifests, matching versions, the icon, the changelog section, hook script paths, skill front matter, and that a release tag matches the version. If the plugin has its own data files (rule sets, config schemas), add checks for them at the marked place.
- `.github/ISSUE_TEMPLATE/` (bug report, suggestion, `config.yml` with the private security link), `.github/pull_request_template.md`, `.github/dependabot.yml` (github-actions monthly, plus the project's package ecosystem if it has one).

Make the bug report ask for what helps with *this* project. For example, for a code checker: the file path, the code and the message; for a writing skill: the input, the output and what was expected; for a CLI: the command and its output. Set the PR checklist to the project's real test commands.

## 7. Tests for code

If the repo has scripts (hooks, checkers, MCP servers), add tests that cover each command or rule, the hook's exit codes and its off switches. Use the project's existing test framework; for plugin scripts in Python with none, use standard-library `unittest` in `tests/` and add no dependencies. Run them (`python3 -m unittest discover -s tests`), then delete any `__pycache__` folders they created.

## 8. Final checks

1. For plugins, `python3 .github/scripts/validate.py` prints `OK`.
2. Tests pass.
3. For plugins, `claude plugin validate .` passes.
4. `git add -A --dry-run` lists only files that should be public.
5. Scan the files that will be committed for private data. Build the pattern from this repo: the user's email and its domain (from `git config user.email`, used only as a search term), their home directory path, company or client names seen in step 1, and any old repo or monorepo name. Add common secrets:
   `git ls-files -co --exclude-standard | xargs grep -niE '<user email>|<email domain>|/home/|/Users/|C:\\Users|api[_-]?key|secret|token|password|BEGIN [A-Z ]*PRIVATE KEY'`
   Matches in test code or policy text can be fine; look at each one and report the rest.
6. Check that no placeholder is left: `grep -rn '{{' .` outside `.git` (GitHub Actions `${{ ... }}` expressions are fine), and no `<...>` instruction text from the templates.

## Rules

- Never commit, push, tag or create the GitHub repo unless the user asks. Leave those to the user.
- Don't delete files the user wrote. If something shouldn't be published, ignore it in `.gitignore` or ask.

## Report to the user

End with: what was wrong (above all, wrong links, repo layout and private data), what changed (grouped), the results of the validators and tests, and the steps left for the user:

1. Commit, push to the default branch, and tag `v<version>`.
2. On GitHub, turn on private vulnerability reporting (Settings → Security).
3. For plugins: submit the repo to the Claude plugin directory, which also runs a safety scan and a policy review.
