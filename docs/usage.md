# Reviewing Git changes

Run `revy` from the directory you want to review. Scroll with `j/k`, jump between hunks with `J/K` and expand nearby lines with Enter. Press Space to mark the displayed patch viewed and move on.

| Command | Comparison |
| --- | --- |
| `revy` or `revy @` | HEAD against the working tree |
| `revy status` | Pick the working tree, a commit or a stack with the keyboard |
| `revy @~1` | Parent of HEAD against the working tree |
| `revy main..@` | Two revision endpoints |
| `revy main...@` | Merge base with main against HEAD |
| `revy --stacked A..B` | First-parent commits, oldest first, up to 256 |
| `revy pr NUMBER [BASE]` | Fetch a GitHub-style pull head from origin and compare from its merge base with BASE (default local HEAD) |
| `revy show [REV]` | One commit, default HEAD, first parent for merges |
| `revy feedback [REV]` | Print current line notes for a comparison to stdout |
| `revy --watch [REV]` | Follow working-tree changes, including when initially clean |

In a stack, `>` and `<` advance and go back one commit. Ctrl+j and Ctrl+k still navigate files. Reopen to resolve the range again.

PR mode fetches only on launch, updating the local `refs/revy/pr/NUMBER` cache. Use an up-to-date base such as `origin/main`. The two commit IDs remain fixed through refresh. Neither the worktree nor the index changes. No comments are sent to the remote.

Git resolves revisions. Working-tree comparisons include non-ignored untracked files. Historical comparisons exclude them and disable editor handoff. Watch mode observes the launch directory recursively and skips Git metadata. Use `r` for changes outside the watched tree or changes to Git references alone. Working-tree comparisons use the requested revision on each Git read.

For `show`, `A..B` and `A...B`, the footer shows abbreviated commit IDs. File changes, context expansion and search all use the same resolved commits, even if a branch moves. Press `r` to resolve the original names again. If a name disappears or refresh fails, the previous comparison stays open. Three dots keep Git’s merge-base interpretation.

## Picking commits

`revy status` lists the working tree and up to 256 first-parent commits, newest first. The header shows the branch, upstream and ahead/behind counts. **Unpushed** uses the local upstream reference without fetching. With no upstream, all commits appear under **Recent**.

| Keys | In the picker |
| --- | --- |
| `j/k`, arrows, `g/G` | Move, or jump to the first or last row. |
| Enter / `w` | Open the selection / working tree. |
| `a` | Compare the upstream merge base to the displayed tip, including unpushed commits beyond the list. |
| Space, move, Enter | Review an inclusive range oldest first. Step with `>` and `<`. |
| `/` | Filter by subject or hash prefix. Ranges still include hidden commits. |
| Esc | Clear a filter or cancel a range. From the diff, close prompts, selections or expanded context first to return here. |
| `r` / `q` | Reload status / quit. |

## Local data and remote access

Revy runs Git in the directory where you launch it. It does not stage, commit or push changes. The `pr` command asks Git to fetch from `origin` using your Git configuration. Ordinary comparisons use local revisions. Git itself may need to retrieve missing objects in a partial clone.

Viewed marks store patch fingerprints. Notes contain the plain text you type. Both live under [local review state](#viewed-files). Pressing `e` launches your [configured editor](configuration.md#external-editor) on the live file. Pressing `y` writes to the terminal clipboard. Review repositories you trust and check screenshots for sensitive content before sharing them.

## Keyboard shortcuts

| Keys | Action |
| --- | --- |
| j / k or ↓ / ↑ | Move down / up in the focused pane |
| i / I | Place a line note / browse notes on this patch |
| b | Review, copy or print notes across files |
| V | Start line selection. Extend with j/k, choose the old/new side with h/l and cancel with Esc |
| y | Copy selected lines or the active file path via terminal OSC 52 |
| T | Cycle syntax themes |
| w | Toggle soft wrapping |
| h / l or ← / → | Scroll both sides horizontally |
| Ctrl+d / Ctrl+u | Move half a page down / up |
| PageDown / PageUp | Move a page down / up |
| 1 / 2 | Focus files / diff |
| [ / ] / = / U | Old side / new side / split / unified. Repeat the same key to restore automatic layout. |
| a | Toggle full-file context |
| Enter | Expand nearby context, toggle a directory or focus the selected file |
| - | Collapse or expand all directories in the sidebar |
| gg / G | First / last row |
| J / K or } / { | Next / previous hunk |
| Ctrl+j / Ctrl+k | Next / previous file |
| / | Find text in the diff |
| n / N | Next / previous matching row across files |
| s | Open status outside watch mode. Esc returns to the current review before you choose a comparison. |
| S | Open or close the scope overview |
| f or Ctrl+p | Fuzzy find a changed file |
| Esc | Cancel a prompt, Git read or scan, or collapse context and clear search highlights |
| Tab or z | Toggle the file sidebar on wide terminals |
| ? | Open shortcuts. Tab switches between compact and full lists. Press / to filter all keys and actions. Use ↑/↓ to scroll, Esc to clear the filter and ? to close. |
| Space | Mark viewed and advance to unreviewed changes |
| O | Visit the next unreviewed file without marking the current one |
| o | Jump to the next unreviewed hunk in the displayed file, wrapping once |
| u | Undo the last hunk or file mark |
| m | Mark and jump to the next unreviewed hunk, or unmark and stay. |
| d | Switch between the full comparison and the latest review round |
| v | Toggle viewed status for the displayed patch |
| r | Refresh and verify all saved marks in the comparison |
| F | Run a read-only final review check |
| e | Open the working-tree file in an external editor |
| q | Quit |

The diff has focus at startup. Press `1` to browse the tree with `j/k` and fold directories with Enter. Press `2` or Enter on a file to return to scrolling and expanding context. To read files in order, stay in the diff and use Ctrl+j/k. On narrow screens the tree stays hidden and `f` opens the file finder.

## Scope overview

Press `S` to see which parts of the project changed. Each path appears once under Source, Tests, Dependencies, Configuration, Migrations, Infrastructure, Docs or Other. Revy uses filename and directory conventions. For example, `src/parser_test.go` goes under Tests and `.github/workflows/build.yml` goes under Infrastructure. Unrecognized paths stay visible in Other.

- Use `j/k` or the arrow keys to select a group. `g/G` jump to the first or last item.
- Press Enter to browse the group, then Enter on a file to open its diff. At 108 columns or wider the selected group’s files also appear beside the summary.
- Esc returns to the groups, then closes the overview. Press `S` at either level to return directly to the patch.

The summary shows file counts, new and deleted files, verified viewed counts and line totals as space allows. The file list shows Git status, review marks and per-file line counts. A tilde marks incomplete counts. Binary files contribute no lines.

Browsing uses the inventory from the latest refresh without reading patches. In watch mode the overview excludes a held path that left the comparison. Live updates resume when you close the overview.

## Renames

Revy marks a detected rename with `R` and shows `old path → new path` in the footer and scope file list. The tree and scope group use the destination. Search for either name with `f`. Copying a path and opening the editor use the destination.

A pure move counts as one file with no added or removed lines. A move with edits shows the original and new versions side by side or in unified view. Review marks belong to the exact move and patch. A reviewed deletion or addition does not automatically acknowledge a rename.

Revy uses Git’s 50% similarity threshold and limits the exhaustive matching step with `-l200`. Git can still pair exact moves in large changes. Major rewrites and unmatched moves appear as separate deletions and additions. A new path that is still untracked appears separately until added to Git. Press `r` after staging changes to refresh the comparison.

## Context

| Key | Context shown |
| --- | --- |
| Enter | Reveal up to ten more lines on each side of the hunk. Repeat as needed. |
| `a` | Show the whole file. Press again or use Esc to collapse. |
| `J/K` | Jump to the first source row of the next or previous original hunk, even in full context. |

Revy keeps the target line visible. The title and gaps show Git’s section names when available. Expansion preserves the original viewed marks.

On first expansion Revy checks both Git object IDs. If they changed, press `r`. The snapshot lasts until collapse, refresh or a file switch. [Oversized reads](#oversized-patches) leave the view intact. Binary and mode-only changes have no text to expand.

## Layout

Automatic layout reserves 40 source columns per side after gutters and borders. With default [pane widths](configuration.md#pane-widths) and three-digit line numbers, expect these layouts.

| Terminal width | Layout |
| --- | --- |
| 80 columns | Unified. Removals precede additions. Unchanged lines appear once with their new number. |
| 96 columns | Old and New side by side. |
| 120 or 160 columns | File tree beside the split diff. |

Separators count omitted lines and point to the next visible row. Enter reveals more context. Above 200,000 screen rows, Revy drops wrapping, then uses split rows without separators if needed.

Scrolling makes the first visible row the target for `e` and Enter. Hunk jumps and searches set their own target. Search reveals wrapped matches and selects the matching side for notes and selections, preferring New on ties.

Press `1` to browse the tree with `j/k`. Enter toggles a directory and `-` toggles the whole tree. Folds survive refreshes. File jumps reveal parent folders. Press `2` to return to the diff. Long paths lose leading directories first, then the filename shortens in the middle to preserve its extension.

### File and review totals

Revy loads one patch when you open a file. If Git returns an empty patch in a working-tree comparison, Revy refreshes once. It keeps the selected path when possible, moves to the nearest remaining file if the path disappeared, or shows “No changes” if the list is empty.

The file list appears from 100 columns when the [layout settings](configuration.md) allow it. Its title shows aggregate additions and deletions when space permits. A tilde marks incomplete totals. Untracked counting covers up to 128 regular files and 1 MiB per refresh. Binary files contribute no lines.

The footer shows the branch or revision, selected path, additions, deletions, hunk position, context mode and viewed state on wider terminals. As space tightens, the context mode and hunk counter give way to the path. When space permits, the footer also shows watch status and the number of files with changed review marks. Warnings take priority over the normal footer.

### Reading the diff

| Cue | Meaning |
| --- | --- |
| Red / green gutter and background | Removed / added source lines. Monochrome terminals use `-` and `+`. |
| Gutter dot | No line on this side. |
| Stronger tint or underline | Edits within a line. Press `T` to cycle [syntax themes](configuration.md#gorgeousbox). |
| Arrows | Unique runs of at least two lines moved within the file (256 KiB comparison limit). |
| `‹` / `›` | Hidden text. Pan with `h/l` or wrap with `w` or `--wrap`. |

Wrapping advances both sides together and numbers only the first screen row. Above 8 MiB of projected text or 200,000 screen rows, lines clip instead. Paths must be UTF-8.

Revy aligns replacements by similarity, ignoring indentation, up to 24 rows and 16,384 comparisons per patch. Larger blocks pair by order. For visible pairs up to 512 bytes per side, Revy compares up to 32 tokens per line. Similar ASCII pairs can fall back to one highlighted span.

## Cancelling Git

Press Esc or Ctrl+C to stop a slow Git read, or `q` to quit. Typing a new command during a cross-file text search stops the scan and runs the command from the displayed file. Cancellation preserves the displayed patch, selection and viewed marks, including during either read of a ROUND file switch.

Cancelling the initial load exits a plain review. In watch mode, `r` or a new filesystem change retries the load. Watch refreshes wait while a prompt is open.

## Reading during live edits

In `--watch`, filesystem changes update the file tree and totals while the displayed patch stays in place. A clean review still opens the first change automatically. If the open patch changes, **File updated** appears in the footer. Press `r` to load the latest version near the same source line and recheck saved marks. Switching away and back also loads the latest patch.

You can keep scrolling, copying and annotating the old version. Viewed marks and notes apply to that version alone. The tree flags the newer patch with `!`. Already loaded context stays available. Reading more context from Git requires a matching file identity. The editor always opens the live working file.

If the path leaves the comparison, **No longer in diff** appears. Its last patch stays available as a temporary entry until you refresh or open another file.

## Finding changes

| Find | Start | Navigate |
| --- | --- | --- |
| Literal, case-sensitive text | `/`, type, Enter | Start at the top of the pane. `n/N` move between matching rows and wrap across files. |
| Changed path | `f` or Ctrl+p, then type letters in order | Ctrl+n / Ctrl+p or arrows move. Enter opens the file. |

Text search highlights visible hits as you type. It includes both sides and context, skips headers and stops once per row. A miss can cost one Git read per remaining file. Esc cancels either search.

Path search ignores ASCII case and favors filenames, consecutive letters and word starts. For example, `rvw` matches `src/review.go`.

## Oversized patches

Revy accepts up to 8 MiB and 100,000 lines of Git patch output per read, including headers. A small edit in a large file can still fit. If a patch exceeds either limit, the tree shows a red `!` and the pane shows **Oversized patch**. Revy discards the partial output. Search reports skipped patches and continues. The final check counts them as unverified.

Press `e` to inspect a regular working file in your editor. For a tracked path, you can inspect the complete change in Git’s pager with `git --literal-pathspecs diff --no-ext-diff --no-textconv HEAD -- path/to/file`. For historical reviews replace `HEAD` with the two commit IDs from the comparison.

You can still navigate to other files. Revy blocks marks and notes on an oversized patch and preserves earlier saved progress. Press `r` to retry after the patch shrinks. Only an exact match restores a saved mark.

## Local notes

| Task | Keys |
| --- | --- |
| Add a note | Press `i` at a hunk, search result or first visible line. A diamond marks the target. |
| Adjust the target | Before typing, use ↑/↓ for the line and ←/→ for the side. Each side can have its own note. |
| Use Vim motions | Press `V`, move with `j/k` and `h/l`, then press `i` at the endpoint. |
| Save / cancel / delete | Enter / Esc / clear the text and press Enter. |
| Browse this patch | Press `I`, move with `j/k`, then Enter to jump or `i` to edit. |

Use `a` for lines outside the visible patch and ALL for files showing a since-viewed diff.

Notes are plain text stored locally in the review state directory under `notes/`, keyed by file and exact patch. Reopening the same patch restores its notes. Different versions keep separate notes. Each patch has a 64 KiB limit. Marking a file viewed keeps its notes. PR mode never publishes them.

## Review feedback

Press `b` to preview all current notes across the comparison. Notes are grouped by file and ordered by source line. All start selected.

- Move with `j/k` and use Space to include or exclude a comment for this export.
- Press `y` to send the selection to the [terminal clipboard](#copying) and stay in the review.
- Press `p` to leave the viewer and print the selection in your terminal.
- Esc or `b` closes the preview. Neither export clears the notes.

For plain stdout without the TUI, run `revy feedback` from the same directory. It prints all matching notes. Use the same comparison as your review, for example `revy feedback main...@` or `revy feedback show HEAD`. For stacks and PRs, use `b` in the open review. A stack export covers the active commit.

```text
src/cache.go
  old 24: Keep the existing timeout.
  new 31: Handle an empty cache key.

tests/cache_test.go
  new 82: Cover the timeout case.
```

The preview checks the current Git patch for each annotated path and rechecks selected patches before export. A change during preview stops export. Reopen the preview to check again. Notes on other versions of a path in the comparison are excluded with a warning. The command sends warnings to stderr and writes nothing to stdout if no notes match. Paths outside the comparison are omitted. Feedback is limited to 1 MiB including space reserved for labels. Revy creates no export file.

## Copying

Copy uses the terminal clipboard protocol. The terminal must allow OSC 52 writes. Selected lines use the displayed text, including expanded tabs and sanitized control characters, up to 1 MiB. Missing sides and omitted context are skipped. Wrapping does not insert extra line breaks.

## Viewed files

A mark belongs to an exact patch at a path. Review a commit, then open **All unpushed**. Identical patches keep their progress. A larger combined patch starts unread. If you mark it and it changes again, **All unpushed** shows a warning while the original commit keeps its checkmark.

| Tree mark | Meaning |
| --- | --- |
| Dot | Saved progress still needs checking. |
| ◐ | Some hunks viewed. |
| ✓ | Whole patch viewed. Only verified whole files count toward completion. |
| Yellow `!` | You marked a different patch in this comparison. Older records without comparison information cannot trigger this warning. |
| Red `!` | [Oversized patch](#oversized-patches). |

| Key | Effect on progress |
| --- | --- |
| `m` | Mark the active gray hunk and jump to the next unread one, wrapping once. Stay on the last one. On green, clear that mark and stay. |
| `o` | Skip to the next unread original hunk without marking. Expanded lines can take notes but cannot mark a hunk. |
| `v` | Toggle the whole patch wherever that exact version appears. |
| Space / `O` | Mark and advance / advance without marking. Both prioritize changed files, then unread and partial files, wrapping in file order. |
| `u` | Undo a mark, return to its file or hunk and restore partial progress and any previous checkpoint. Notes stay intact. |
| `r` or `R` | Refresh the list, load the active patch and recheck all saved marks. New files start unread. Removed paths leave the count. |

**Verification.** Startup reads only the active patch. Refresh checks up to 32 tracked paths per Git read, retries smaller batches above patch limits and checks renames and untracked paths individually. Oversized files stay unverified. Space and `O` check remaining batches as needed. Esc preserves completed results and leaves dots on unchecked files. If files change during verification, refresh again.

**Undo.** Revy keeps up to 32 changes in memory, allowing 4 MiB each for checkpoint text and mark records. Successful refresh, switching stack commits and quitting clear undo history. A changed patch or record blocks undo. A failed save keeps the current file open.

**Storage.** Marks survive restarts under `$XDG_STATE_HOME/revy/viewed` on Linux and macOS. An unset, empty or relative base falls back to `~/.local/state`. Each launch directory has separate history, keeping the newest marks within 1 MiB per path.

### Review rounds

Mark every working-tree file viewed and leave Revy open. After another edit, press `r` to reload and check marks, then `d` to compare rounds. Refresh alone keeps the current mode.

| Mode | What you see |
| --- | --- |
| Blue **ALL** | Full Git comparison. Use this for context expansion, hunk marks and notes. |
| Amber **ROUND** | Previously reviewed text on the left and current text on the right. **Full patch** indicates a new file or missing snapshot. |

In ROUND, verified files stay dimmed. Ctrl+j/k, tree navigation and text search skip them. Open one explicitly with `f`. Space accepts the whole current patch. The checkpoint advances when every file is viewed again. Reverted paths that leave the comparison disappear. Tree and scope totals and the final check always cover the full comparison.

Press `d` or Esc outside prompts and searches to restore ALL and the original scroll position. After a clean manual refresh, Esc revisits the last patch read-only. Press Esc again to return, `r` to retry or `q` to quit. Watch mode picks up new changes automatically. Empty stack commits still allow `<` and `>`.

**Snapshot limits.** The completed and incoming rounds each hold up to 128 recent snapshots, 256 KiB per file and 4 MiB total. Only text captured when marking in this session is available. Quitting discards snapshots and keeps saved marks. Historical comparisons, binaries, symlinks, deletions and files differing from Git’s blob have no snapshot.

## Final review check

Press `F` before finishing. The report shows the comparison, UTC completion time and counts of viewed, changed, partially viewed, unread and unverified files. Scroll with `j/k`. Press Esc to interrupt the check or close the report. The displayed patch, saved marks and notes stay unchanged. Use `r` to refresh and revalidate the review, then `O` to visit unreviewed files.

The check lists the current comparison and reads every patch, including files without marks. It flags new and removed paths, differences from the open patch, moved references and changes detected during the check. It distinguishes binary, mode-only and empty files from failed reads, incomplete hunks and oversized patches. Binary and mode-only changes remain listed even if marked viewed.

| Comparison | What Revy checks |
| --- | --- |
| Working tree | Resolve the base again and compare with the last refresh. |
| Historical | Read pinned commits and check whether local names still point to them. |
| Stack | Check the selected commit and compare the local first-parent list. |
| PR | Use the local base and cached pull ref without fetching. |

Reopen a stack or PR to update its snapshot.

Results describe local observations during the check. A file or reference can change again. Revy never approves changes automatically.

## Syntax highlighting

The native Blood lexer selects a language by extension. It covers Blood, Rust, Swift, Kotlin, JavaScript and TypeScript, Python, shell, JSON, C-family files, SQL, YAML, TOML and patches. Go uses a dedicated local lexer for keywords, predeclared names, literals and comments. Markdown highlights hash headings, single-backtick code and fenced blocks. A recognized fence language selects its lexer, including Go. Unknown languages get a uniform code color. Zig uses generic highlighting. Other files retain diff colors.

Each pane tracks multiline tokens independently within a hunk. The lexer starts fresh at each hunk because omitted lines can change the language state. A hunk starting inside a comment or string can therefore have inaccurate colors. Inline changes use a stronger background while search matches take precedence.

Only the selected patch retains tokens. The lexer skips rows over 4 KiB per side and stops at 512 KiB of displayed source or 65,536 colored spans per file. These limits affect color only.
