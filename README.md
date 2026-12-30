# Revy

Revy is a keyboard-driven Git diff viewer for the terminal. Review changes side by side, leave line notes and mark hunks or files as viewed.

Run `revy --watch` while you or a coding agent edits files. The patch you’re reading stays still. Revy flags changes to reviewed files so you can [see what changed since your last pass](docs/usage.md#review-rounds).

![Revy showing a Go cache change with inline edits, a compact file tree and three of five files viewed](docs/assets/revy.png)

## Try it

On macOS or Arch Linux, install Git, [Blood 0.0.25](docs/installation.md) and [just](https://just.systems/). From the Revy checkout, build and review the latest commit.

```sh
blood pkg fetch
just build
./revy show
```

Press `J` to jump to the next hunk, Enter to reveal context and Space to mark the file viewed and advance. Press `?` for shortcuts or `q` to quit.

## Review your own changes

Run `just install` and add `~/.local/bin` to your PATH. In a Git repository with at least one commit, choose a comparison.

```sh
revy            # Staged, unstaged and untracked changes against HEAD
revy status     # Pick the working tree, a commit or a range
revy --watch    # Follow working-tree edits, even from a clean start
revy main...@   # Review the current branch from its merge base with main
```

Press `i` to leave a local note and `b` to [collect feedback](docs/usage.md#review-feedback). Before you finish, press `F` to [check for missed or changed files](docs/usage.md#final-review-check).

[Documentation](docs/README.md) · [Keyboard shortcuts](docs/usage.md#keyboard-shortcuts) · [Configuration](docs/configuration.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
