# Revy

Revy is a keyboard-driven Git diff viewer for the terminal, written in [Blood](https://github.com/anomalyco/blood). Review changes side by side, leave line notes and mark hunks or files as viewed.

Run `revy --watch` while you or a coding agent edits files. The patch you’re reading stays still. Revy flags changes to reviewed files so you can [see what changed since your last pass](docs/usage.md#review-rounds).

![Revy showing a Go cache change with inline edits, a compact file tree and three of five files viewed](docs/assets/revy.png)

> [!NOTE]
> Revy is a personal project. I’m exploring how well Blood works for a fast, lightweight terminal diff viewer. The toolchain is still evolving, so Revy pins the compiler and dependencies. [Why Blood?](docs/adr/language.md)

## Try it

On macOS or Arch Linux, install Git, [Blood 0.0.25](docs/installation.md) and [just](https://just.systems/). From the Revy checkout, install to `~/.local/bin` and review the latest commit.

```sh
blood pkg fetch
just install
export PATH="$HOME/.local/bin:$PATH"
revy show
```

Press `J` to jump to the next hunk, Enter to reveal context and Space to mark the file viewed and advance. Press `?` for shortcuts or `q` to quit.

## Review your own changes

In a Git repository with at least one commit, choose a comparison.

```sh
revy            # Staged, unstaged and untracked changes against HEAD
revy status     # Pick the working tree, a commit or a range
revy --watch    # Follow working-tree edits, even from a clean start
revy main...@   # Review the current branch from its merge base with main
```

Press `i` to leave a local note and `b` to [collect feedback](docs/usage.md#review-feedback). Before you finish, press `F` to [check for missed or changed files](docs/usage.md#final-review-check).

## Performance

`just perf` measures Revy with and without syntax highlighting. Plain text provides the baseline. Rust exercises Blood’s built-in highlighter and Go exercises [Revy’s own lexer](docs/adr/go-highlighting.md). Each [benchmark](docs/requirements.md) replaces 2,000 lines and adds 31 untracked files.

The table shows the highest value for each metric across the three workloads in one run on Arch Linux (Ryzen 7 5800X, Blood 0.0.25).

| Metric | Target | Measured |
| --- | ---: | ---: |
| First useful frame, median of 5 launches | ≤ 50 ms | 8.05 ms |
| Scroll response, p99 of 200 keys | ≤ 4 ms | 0.13 ms |
| CPU time for launch, 200 keys, 2 file switches and exit | ≤ 150 ms | 24.78 ms |
| Peak resident memory | ≤ 24 MiB | 16.16 MiB |
| Terminal writes during 1 idle second | 0 | 0 |
| Executable size | ≤ 2 MiB | 1.959 MiB |

[Documentation](docs/README.md) · [Glossary](docs/glossary.md) · [Keyboard shortcuts](docs/usage.md#keyboard-shortcuts) · [Configuration](docs/configuration.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
