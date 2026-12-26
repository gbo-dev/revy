# External editor

Press `e` to give the terminal to your editor. Lumen chooses the first nonempty value of `LUMEN_EDITOR`, `VISUAL` and `EDITOR`, falling back to `vi`. Set one executable name or path, for example `LUMEN_EDITOR=nvim`. Lumen passes `+line` and the file as separate arguments. The VS Code executable `code` receives `--wait --goto file:line`. For other flags or argument formats, use a wrapper executable.

The working-tree gutter determines the target. For a deletion Lumen picks the nearest visible working-tree line, preferring the following line on ties. A hunk header opens the first working-tree line of that hunk. Files without line information open at line 1. Deleted files and symlink paths are unavailable.

Close the editor to reload the review. Lumen follows the same path and source line when possible. If the file is clean, Lumen selects the next file or the preceding one at the end of the list. If the entire review is clean, Lumen exits.
