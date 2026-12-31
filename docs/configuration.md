# Configuration

Revy reads `$XDG_CONFIG_HOME/revy/config` once at startup. When the base is unset, empty or relative, it uses `~/.config/revy/config`. The file is optional. Copy [config.example](../config.example) to that path to start with these defaults.

```ini
file_width = auto
hunk_bar_width = 1/4
old_percent = 50
compact_folders = true
wrap = false
theme = dark
solid_background = false
syntax_theme = gorgeousbox
borders = false
header_margin = false
```

- `file_width` accepts `auto` or a fixed number of columns starting at 16. Auto fits the longest tree entry including indentation, with a minimum of 16 columns and a cap of 22% of the terminal or 36 columns, whichever is smaller. Folding directories keeps the width stable. Fixed widths are capped at half the terminal. The tree hides below 100 columns. Auto also hides it when the split would leave fewer than 40 source columns per side. A fixed width keeps the tree visible from 100 columns.
- `hunk_bar_width` sets the active hunk indicator to `1/8` (▏), `1/4` (▎, default) or `1/2` (▌) of a terminal cell. Line numbers and code stay in place.
- `old_percent` assigns 20 to 80 percent of the remaining width to the old pane. The new pane gets the rest. A non-default split takes precedence over the 40-column target when at least 88 columns remain for the diff.
- `compact_folders` displays chains of single-child directories as one expandable row.
- `wrap` enables soft wrapping. Use `--wrap` at launch or press `w` to toggle wrapping during review.
- `theme` accepts `dark` and `light`. Use `--light` or `--dark` to override it at launch.
- `solid_background` defaults to `false` so Revy inherits the terminal background. Set it to `true` to paint the entire screen pure black (`#000000`) in dark mode or white (`#ffffff`) in light mode while preserving diff highlights. Window-wide opacity and monochrome terminals can override this.
- `syntax_theme` defaults to `gorgeousbox`, which pairs GorgeousBox dark with Revy light. Choose `revy` for the original dark and light palettes or `terminal` for ANSI syntax colors. Press `T` to cycle through syntax themes for this session. Light mode cycles between Revy and Terminal because GorgeousBox shares the Revy light palette.
- `header_margin` adds a blank row below the headings in the file tree, diff panes, pickers and review panels. It defaults to `false`. Short panels omit the margin to keep content visible.
- `borders` draws a shared frame. The command-line flags `--borders` and `--no-borders` take precedence.

Use one setting per line. Comments start with `#`. Invalid settings, unreadable files and files over 16 KiB produce a warning and fall back to defaults.

## GorgeousBox

The dark source pane uses warm white (`#ebdbb2`) on the configured background. Comments use `#665c54`, keywords `#fb4934`, functions `#eebd35`, strings `#98971a`, types `#8ec07c` and variables, parameters and properties `#7fa2ac`. Numbers and constants retain Revy’s amber.

## External editor

Press `e` to give the terminal to your editor. Revy chooses the first nonempty value of `REVY_EDITOR`, `VISUAL` and `EDITOR`, falling back to `vi`. Set one executable name or path, for example `REVY_EDITOR=nvim`. Revy passes `+line` and the file as separate arguments. The VS Code executable `code` receives `--wait --goto file:line`. For other flags or argument formats, use a wrapper executable.

The working-tree gutter determines the target. For a deletion Revy picks the nearest visible working-tree line, preferring the following line on ties. Scrolling targets the first visible row. A search or hunk jump targets its result. Files without line information open at line 1. Deleted files and symlink paths are unavailable.

Close the editor to reload the review. Revy follows the same path and source line when possible. If the file is clean, Revy selects the next file or the preceding one at the end of the list. If the entire review is clean, Revy exits unless watch mode is active.
