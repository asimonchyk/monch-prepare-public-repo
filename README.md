# Prepare Public Repo

A Claude Code skill that gets a repository ready to publish on GitHub. For Claude Code plugins, it also gets the repository ready for a plugin marketplace and the Claude plugin directory.

Ask Claude to "prepare this repo for public release" or run `/prepare-public-repo [path]`. Claude then:

1. **Surveys the repo before changing anything.** It finds links that point to the wrong repo or a monorepo path, links to missing files, tool folders that shouldn't be published, and wording that refers to the author's own machine or accounts.
2. **Works out the owner details** (GitHub owner, author, license) from the git remote, an existing LICENSE and the manifests. If it can't find them, it asks once.
3. **For plugins, completes the manifests:** `plugin.json` (homepage, repository, license, support and privacy URLs, network hosts) and a `marketplace.json` so the repo works as its own marketplace. It then runs `claude plugin validate`.
4. **Adds the repository files:** README install section, LICENSE, PRIVACY, SECURITY, CONTRIBUTING, CODE_OF_CONDUCT, CHANGELOG, `.editorconfig`, `.gitattributes` and `.gitignore`. Existing files are merged, not replaced.
5. **Adds GitHub setup:** a CI workflow with a manifest validator, issue and PR templates, and Dependabot.
6. **Adds tests** for any hooks or scripts the repo contains.
7. **Runs final checks:** validators, tests, the list of files git would commit, a scan for private data (your email, home paths, keys and tokens), and leftover placeholders.

It never commits, pushes, tags or creates the GitHub repository. It ends with a report of what was wrong, what changed, and the steps left for you.

Works for Claude Code plugins, standalone skills, and other projects (apps, libraries, CLIs). Plugin-only steps are skipped for projects that aren't plugins.

## Install

From the Claude plugin directory, once listed: search for **Prepare Public Repo**.

Or add this repository as a marketplace in Claude Code:

```
/plugin marketplace add asimonchyk/monch-prepare-public-repo
/plugin install monch-prepare-public-repo@monch-prepare-public-repo
```

## What runs on your machine

- No hooks, MCP servers or network access.
- Claude reads and writes files in the repository you point it at, and runs local commands: `git`, `grep`, `find`, `python3` and `claude plugin validate`.
- The `validate.py` script it copies into your repo uses only the Python standard library.

See [PRIVACY.md](PRIVACY.md) and [SECURITY.md](SECURITY.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[MIT](LICENSE)
