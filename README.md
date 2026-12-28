# Revy

**Review the code you ship.** Revy is a keyboard-driven Git diff viewer for the terminal. Read changes side by side, leave local notes and pick up where you left off.

Run `revy --watch` while you or a coding agent edits files. The patch you’re reading stays still. If a reviewed file changes, Revy flags it so you can take another look.

![Revy showing a Go cache change with inline edits, a compact file tree and three of five files viewed](docs/assets/revy.png)

## Try it

Revy targets macOS and Arch Linux. With Git, [Blood 0.0.25](docs/installation.md) and [just](https://just.systems/) installed, run these commands from the Revy checkout.

```sh
blood pkg fetch
just install
export PATH="$HOME/.local/bin:$PATH"
revy show       # Review the latest commit
```

Inside a Git repository with at least one commit, choose what to review.

```sh
revy            # Staged, unstaged and untracked changes against HEAD
revy --watch    # Follow working-tree edits
revy main...@   # Review the current branch from its merge base with main
```

## Review a change

| Keys | Action |
| --- | --- |
| `s` | Explore the scope of the change |
| `j` / `k` · `J` / `K` | Scroll · jump between hunks |
| `Ctrl+j` / `Ctrl+k` | Next / previous file |
| `Enter` / `a` / `Esc` | Expand nearby lines / show the full file / collapse |
| `i` / `b` | Leave a line note / collect [review feedback](docs/usage.md#review-feedback) |
| `m` / `Space` | Mark a hunk / file viewed and advance |
| `u` / `U` | Undo a review mark / toggle unified view |
| `o` / `O` | Jump to the next unreviewed hunk / file |
| `r` / `F` | Recheck saved marks / run the final review check |
| `?` / `q` | Show keys / quit |

[Documentation](docs/README.md) · [Usage](docs/usage.md) · [Configuration](docs/configuration.md) · [Performance](docs/requirements.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
