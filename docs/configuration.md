# External editor

Press `e` to give the terminal to your editor. Revy chooses the first nonempty value of `REVY_EDITOR`, `VISUAL` and `EDITOR`, falling back to `vi`. Set one executable name or path, for example `REVY_EDITOR=nvim`. Revy passes `+line` and the file as separate arguments. The VS Code executable `code` receives `--wait --goto file:line`. For other flags or argument formats, use a wrapper executable.

The working-tree gutter determines the target. For a deletion Revy picks the nearest visible working-tree line, preferring the following line on ties. A hunk header opens the first working-tree line of that hunk. Files without line information open at line 1. Deleted files and symlink paths are unavailable.

Close the editor to reload the review. Revy follows the same path and source line when possible. If the file is clean, Revy selects the next file or the preceding one at the end of the list. If the entire review is clean, Revy exits unless watch mode is active.
