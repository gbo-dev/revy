# Reviewing local changes

Run `revy` from the directory you want to review.

| Command | Comparison |
| --- | --- |
| `revy` or `revy @` | HEAD against the working tree |
| `revy @~1` | Parent of HEAD against the working tree |
| `revy main..@` | Two revision endpoints |
| `revy main...@` | Merge base with main against HEAD |
| `revy show [REV]` | One commit, default HEAD, first parent for merges |
| `revy --watch [REV]` | Follow working-tree changes, including when initially clean |

Git resolves revisions. Working-tree comparisons include non-ignored untracked files. Historical comparisons exclude them and disable editor handoff. Watch mode observes the launch directory recursively and skips Git metadata. Use `r` for changes outside the watched tree or changes to Git references alone. Moving references are resolved by Git on each request.

| Keys | Action |
| --- | --- |
| j / k | Move down / up |
| gg / G | First / last row |
| J / K | Next / previous hunk |
| Ctrl+h / Ctrl+l | Previous / next file |
| / | Find text in the diff |
| n / N | Next / previous matching row across files |
| f or Ctrl+p | Fuzzy find a changed file |
| Esc | Cancel a prompt, Git read or scan, or clear search highlights |
| z | Toggle the file sidebar on wide terminals |
| ? | Toggle key hints |
| v | Toggle viewed status for the displayed patch |
| r | Refresh files and the selected patch |
| e | Open the working-tree file in an external editor |
| q | Quit |

Terminals that send the same byte for Backspace and Ctrl+h will move to the previous file with either key.

Revy shows all hunks in the selected file side by side, with the context Git supplies. Unchanged stretches between hunks are omitted. Use `J` and `K` to jump between hunk headers.

Revy asks Git for one patch at a time. At 100 columns the file list appears. The header counts additions and deletions in the selected file. Each gutter shows its own source line number. Deletions and additions pair by order. Short, similar ASCII pairs highlight the differing span. Long lines clip at pane boundaries. Paths must be UTF-8. Renames appear as removal and addition. Returning from the editor refreshes the review. Use `--watch` to follow external changes automatically.

The dim `╱` pattern marks the missing side of an addition or deletion.

## Cancelling Git

Press Esc to stop a slow Git read or `q` to quit. Revy keeps the previous patch, selection and viewed marks. Cancelling the initial load exits a plain review. In watch mode, `r` or a new filesystem change retries the load. Watch refreshes wait while a search or file prompt is open.

## Finding changes

Type `/` and a literal, case-sensitive query. Matches on screen light up as you type. Press Enter to jump forward from the cursor. Search includes both sides and context lines, skips patch headers and wraps around the review. Multiple hits on a row share one stop. Press `n` or `N` to continue. Revy checks other patches on demand, so a miss can require one Git invocation per remaining file. Esc can interrupt the scan even while Git is reading a patch.

Press `f` or Ctrl+p and type part of a path. Letters must appear in order. For example, `rvw` matches `src/review.go`. The picker ignores ASCII case and favors filename matches, consecutive letters and word starts. Move with Ctrl+n / Ctrl+p or the arrow keys. Enter opens the selection and Esc returns to the diff.

## Viewed files

Press `v` to mark the displayed file viewed or clear the mark. A checkmark means the displayed patch matches the saved version. A dot means a mark exists but its patch has yet to load. An exclamation mark means the patch changed since review. Open a file to verify its mark. To accept an updated patch, press `v` again.

State is local to the directory you launched from. Opening a subdirectory starts a separate review. Marks persist under `$XDG_STATE_HOME/revy/viewed` on Linux and macOS. An unset, empty or relative base falls back to `~/.local/state`. No marks are sent to a hosting service.

## Syntax highlighting

The native Blood lexer selects a language by extension. It covers Blood, Rust, Swift, Kotlin, JavaScript and TypeScript, Python, shell, JSON, C-family files, SQL, YAML, TOML and patches. Go uses a dedicated local lexer for keywords, predeclared names, literals and comments. Zig uses generic highlighting. Other files retain diff colors.

Each pane tracks multiline tokens independently within a hunk. The lexer starts fresh at each hunk because omitted lines can change the language state. A hunk starting inside a comment or string can therefore have inaccurate colors. Inline change emphasis takes precedence over syntax.

Only the selected patch retains tokens. The lexer skips rows over 4 KiB per side and stops at 512 KiB of displayed source or 65,536 colored spans per file. These limits affect color only.
