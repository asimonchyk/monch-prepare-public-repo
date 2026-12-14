# Security Policy

This plugin contains one skill: instructions and file templates. It has no hooks, MCP servers or network access. When you use it, Claude reads and writes files in the repository you choose and runs local commands (`git`, `grep`, `python3`, `claude plugin validate`). It never commits, pushes or tags unless you ask. The template `validate.py` it copies into your repository uses only the Python standard library and reads only that repository's files.

If you find a security problem, for example a way the instructions or templates could be abused to make Claude act against the user or leak private data, please report it privately through [GitHub's private vulnerability reporting](https://github.com/asimonchyk/monch-prepare-public-repo/security/advisories/new) instead of opening a public issue.

Only the latest release is supported.
