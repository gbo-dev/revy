# Security policy

## Report a vulnerability

Please [report vulnerabilities privately on GitHub](https://github.com/gbo-dev/revy/security/advisories/new). If private reporting is unavailable, open an issue asking for a private contact and leave out the vulnerability details.

Include the output of `revy --version`, the commit if known, your operating system, terminal and Git version. Describe the impact and the shortest steps that reproduce the problem. Use a disposable repository and redact private paths, source code, notes and credentials.

Security fixes target the latest commit on `main`.

## What Revy trusts

Revy relies on your local environment, Git configuration, repository configuration and chosen editor. Review changes in a repository you control. Revy should handle untrusted patch text, filenames and commit messages safely.

Please report cases where reviewing a change can trigger terminal commands, launch programs unexpectedly, access unintended files, disclose notes, bypass resource limits or hide changes from the reviewer.

Notes are stored locally as plain text. Copying sends text to the terminal clipboard. The `pr` command fetches from `origin`, and Git may retrieve missing objects in a partial clone. See [local data and remote access](docs/usage.md#local-data-and-remote-access) for details.
