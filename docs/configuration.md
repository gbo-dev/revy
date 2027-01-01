# Configuration

Revy reads `$XDG_CONFIG_HOME/revy/config` once at startup. If the base is unset, empty or relative, it uses `~/.config/revy/config`. Copy [config.example](../config.example) there or set just the options you need.

Use one `key = value` per line. Comments start with `#`. If the file is unreadable, invalid or larger than 16 KiB, Revy warns and uses the defaults.

| Setting | Default | What it controls |
| --- | --- | --- |
| `file_width` | `auto` | Fit the file tree to its contents or set a fixed width of at least 16 columns. |
| `hunk_bar_width` | `1/4` | Width of the active hunk bar in a cell. Choose `1/8` (▏), `1/4` (▎) or `1/2` (▌). |
| `old_percent` | `50` | Percentage of diff width for the **Old** pane (20–80). **New** gets the rest. |
| `compact_folders` | `true` | Combine single-child directories into one expandable row. |
| `wrap` | `false` | Soft-wrap long lines. Start with `--wrap` or toggle with `w`. |
| `theme` | `dark` | Choose `dark` or `light`. Override with `--dark` or `--light`. |
| `solid_background` | `false` | Inherit the terminal background. Set to `true` for black in dark mode or white in light mode. |
| `syntax_theme` | `gorgeousbox` | Choose [GorgeousBox](#gorgeousbox), `revy` or `terminal` (ANSI colors). Press `T` to cycle for this session. |
| `borders` | `false` | Draw a shared frame. Override with `--borders` or `--no-borders`. |
| `header_margin` | `false` | Leave a blank row below headings when space permits. |

## Pane widths

The tree hides below 100 columns. Automatic width fits the longest indented entry, even when folded, within 16–36 columns and at most 22% of the terminal. Fixed widths can use up to half the terminal.

Automatic layout hides the tree if either side would have fewer than 40 source columns. A custom split takes priority when the diff has at least 88 columns. For example, `old_percent = 40` gives 40% to Old and 60% to New.

## GorgeousBox

GorgeousBox is a dark Gruvbox theme inspired by gruvbox-baby. It pairs warm white text with red keywords, gold functions and green strings. In light mode it shares Revy’s palette, so `T` cycles between Revy and Terminal.

## External editor

Press `e` to open the live working-tree file. Revy uses the first nonempty setting in this order.

| Priority | Editor |
| --- | --- |
| 1 | `REVY_EDITOR` (for example, `REVY_EDITOR=nvim`) |
| 2 | `VISUAL` |
| 3 | `EDITOR` |
| 4 | `vi` |

Set a single executable name or path. Revy passes `+line` and the path, or `--wait --goto file:line` for VS Code’s `code`. Use a wrapper for extra flags.

Revy opens the search result, hunk jump or first visible line. For a deletion it picks the nearest visible working-tree line. Deleted files and symlinks are unavailable. Closing the editor refreshes the review near the same line when possible.
