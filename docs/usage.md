# Reviewing local changes

Run `lumen-blood` from the directory you want to review.

| Keys | Action |
| --- | --- |
| j / k | Move down / up |
| gg / G | First / last row |
| J / K | Next / previous hunk |
| Ctrl+h / Ctrl+l | Previous / next file |
| z | Toggle the file sidebar on wide terminals |
| ? | Toggle key hints |
| e | Open the working-tree file in an external editor |
| q | Quit |

Terminals that send the same byte for Backspace and Ctrl+h will move to the previous file with either key.

The viewer lists tracked changes against HEAD and non-ignored untracked paths under the working directory. It asks Git for one patch at a time. At 100 columns the file list appears. The header counts additions and deletions in the selected file. Each gutter shows its own source line number. Deletions and additions pair by order. Short, similar ASCII pairs highlight the differing span. Long lines clip at pane boundaries. File reads are synchronous and require UTF-8 text paths. Renames appear as removal and addition. Returning from the editor refreshes the review. Restart to pick up other external changes.

## Syntax highlighting

The native Blood lexer selects a language by extension. It covers Blood, Rust, Swift, Kotlin, JavaScript and TypeScript, Python, shell, JSON, C-family files, SQL, YAML, TOML and patches. Go uses a dedicated local lexer for keywords, predeclared names, literals and comments. Zig uses generic highlighting. Other files retain diff colors.

Each pane tracks multiline tokens independently within a hunk. The lexer starts fresh at each hunk because omitted lines can change the language state. A hunk starting inside a comment or string can therefore have inaccurate colors. Inline change emphasis takes precedence over syntax.

Only the selected patch retains tokens. The lexer skips rows over 4 KiB per side and stops at 512 KiB of displayed source or 65,536 colored spans per file. These limits affect color only.
