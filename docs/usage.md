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

Run `revy status` to see the working tree and the latest 256 first-parent commits, newest first. The picker uses about half the terminal height and highlights subject prefixes like `view:` and `feat(cli):`. The header shows the current branch and its configured upstream, with Git’s ahead and behind counts. **Unpushed** means the commit is absent from the local upstream reference. Revy does not fetch. Without an upstream, all commits appear under **Recent**.

- Move with `j/k` or the arrows. Use `g/G` for the first or last row. Enter opens the selected comparison.
- Press `w` to open the working tree from any row.
- Press `a` to review all unpushed commits in one combined diff, even beyond the 256 listed. It compares the merge base with the displayed tip, excluding working-tree edits and upstream-only changes.
- Press Space on a commit, move to the other end of the range and press Enter. Both endpoints are included. Review oldest first with `>` and `<`.
- Press `/` to filter by subject or hash prefix, then use the arrows and Enter. Filtering leaves intervening commits in a selected range.
- Esc backs out of the diff to the picker after closing any active prompt, selection or expanded context. In the picker, Esc clears the filter or cancels a range. Press `r` to reload status or `q` to quit.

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

Start with Git’s hunks. Press Enter to reveal up to ten more lines on either side of the current hunk, repeating as needed. Press `a` for the whole file. Press `a` again or Esc to collapse. The target source line stays visible even when it would otherwise be hidden. Revy keeps its screen position where space allows. `J` and `K` jump to the first source row of each original hunk, even with full context. When Git supplies a function or section name, the pane title shows it for the current hunk. Gaps show the next section beside the unchanged line count. The raw `@@` ranges stay hidden.

The first expansion reads a full patch through Git and checks both object IDs against the displayed patch. If they differ, press `r` to refresh. Expansion leaves viewed marks tied to the original patch. Further expansions use the same snapshot until collapse, refresh or a file switch. If expansion exceeds the [patch limits](#oversized-patches), the current view stays open. Binary and mode-only changes have no text to expand.

## Layout

Revy chooses a layout from the space left after line numbers and borders. With default settings and three-digit gutters, 80 columns shows a unified diff, 96 shows two sides, and 120 or 160 adds the tree. Automatic layout reserves 40 source columns per side. Wider split views leave up to two blank columns between panes and one at the right edge. In unified view a replacement shows the removed line immediately above its addition. Unchanged lines appear once with their new number. Wrapping works in all layouts.

A separator counts omitted lines between disconnected ranges. It anchors to the next visible source row. Enter reveals context and the count shrinks as the gap closes. The display map for unified lines, wrapping and separators is limited to 200,000 screen rows. Over that limit Revy drops wrapping, then falls back to split rows without separators if necessary.

Vertical motions scroll the diff immediately without a row cursor. After scrolling, the first visible row anchors `e` and Enter. Hunk jumps and search matches set their own target. Use search to target an exact line on a short page. Wrapped searches reveal the matching part of the line. In split and unified views, notes and line selections start on the matching side. If both sides match, Revy prefers the new side.

Red and green line numbers and backgrounds distinguish deletions and additions. The code starts directly after the gutter. A stronger tint marks inline changes. Color terminals omit the change signs in both unified and split views. Monochrome terminals keep them. The default pairs GorgeousBox syntax with Lumen-inspired diff colors. Press `T` to cycle through GorgeousBox, Revy and Terminal. The footer names the selected theme. This keeps your background mode and leaves the [startup settings](configuration.md) unchanged.

Adjust the [pane widths and compact folders](configuration.md) in the optional user config. Long paths drop leading directories first, as in `…/module/one.go`. A long filename gets a middle ellipsis to keep the extension visible. Panes are borderless by default. Use `revy --borders` for a frame with shared edges around the file tree and diff panes.

Press `1` to focus the file tree. Move with `j` and `k` to preview a file or highlight a directory. Enter folds or opens a directory and `-` toggles the entire tree. Folding leaves the current patch open. File jumps and picker results reveal their parent folders. The tree keeps folds across refreshes and shows Git status alongside viewed marks. Press `2` to return to the diff.

### File and review totals

Revy loads one patch when you open a file. The file list appears from 100 columns when the [layout settings](configuration.md) allow it. Its title shows aggregate additions and deletions when space permits. A tilde marks incomplete totals. Untracked counting covers up to 128 regular files and 1 MiB per refresh. Binary files contribute no lines.

The footer shows the branch or revision, selected path, additions, deletions, hunk position, context mode and viewed state on wider terminals. As space tightens, the context mode and hunk counter give way to the path. When space permits, the footer also shows watch status and the number of files with changed review marks. Warnings take priority over the normal footer.

### Reading the diff

Each gutter shows its own source line number. Replacement blocks of up to 24 rows align by similarity, ignoring indentation for matching. A 16,384-comparison budget per patch bounds this work. Larger blocks pair by order. Arrows mark unique matching runs of two or more removed and added lines within a file, with a 256 KiB comparison limit. On visible pairs up to 512 bytes per side, Revy compares up to 32 tokens per line and highlights individual edits around shared words. Similar ASCII pairs can fall back to highlighting one changed span.

The `‹` and `›` markers show which edges hide text. Pan with `h` and `l`. Use `w` or `--wrap` for soft wrapping. Both sides advance together, with line numbers only on the first screen row. Wrap falls back to clipping above 8 MiB of projected text or 200,000 screen rows. Paths must be UTF-8. Returning from the editor refreshes the review.

A gutter dot marks the missing side of an addition or deletion. Missing sides and unchanged lines use the [configured background](configuration.md). In monochrome terminals, `+` and `-` appear beside changed line numbers and underlines identify edits within the line.

## Cancelling Git

Press Esc or Ctrl+C to stop a slow Git read, or `q` to quit. Typing a new command during a cross-file text search stops the scan and runs the command from the displayed file. Cancellation preserves the displayed patch, selection and viewed marks, including during either read of a ROUND file switch.

Cancelling the initial load exits a plain review. In watch mode, `r` or a new filesystem change retries the load. Watch refreshes wait while a prompt is open.

## Reading during live edits

In `--watch`, filesystem changes update the file tree and totals while the displayed patch stays in place. A clean review still opens the first change automatically. If the open patch changes, **File updated** appears in the footer. Press `r` to load the latest version near the same source line and recheck saved marks. Switching away and back also loads the latest patch.

You can keep scrolling, copying and annotating the old version. Viewed marks and notes apply to that version alone. The tree flags the newer patch with `!`. Already loaded context stays available. Reading more context from Git requires a matching file identity. The editor always opens the live working file.

If the path leaves the comparison, **No longer in diff** appears. Its last patch stays available as a temporary entry until you refresh or open another file.

## Finding changes

Type `/` and a literal, case-sensitive query. Matches on screen light up as you type. Press Enter to find the first match starting at the top of the pane. Search includes both sides and context lines, skips patch headers and wraps around the review. Multiple hits on a row share one stop. Press `n` or `N` to continue. Revy checks other patches on demand, so a miss can require one Git invocation per remaining file. Esc can interrupt the scan even while Git is reading a patch.

Press `f` or Ctrl+p and type part of a path. Letters must appear in order. For example, `rvw` matches `src/review.go`. The picker ignores ASCII case and favors filename matches, consecutive letters and word starts. Move with Ctrl+n / Ctrl+p or the arrow keys. Enter opens the selection and Esc returns to the diff.

## Oversized patches

Revy accepts up to 8 MiB and 100,000 lines of Git patch output per read, including headers. A small edit in a large file can still fit. If a patch exceeds either limit, the tree shows a red `!` and the pane shows **Oversized patch**. Revy discards the partial output. Search reports skipped patches and continues. The final check counts them as unverified.

Press `e` to inspect a regular working file in your editor. For a tracked path, you can inspect the complete change in Git’s pager with `git --literal-pathspecs diff --no-ext-diff --no-textconv HEAD -- path/to/file`. For historical reviews replace `HEAD` with the two commit IDs from the comparison.

You can still navigate to other files. Revy blocks marks and notes on an oversized patch and preserves earlier saved progress. Press `r` to retry after the patch shrinks. Only an exact match restores a saved mark.

## Local notes

Press `i` at a hunk, search result or the first visible line. A diamond marks the target and the prompt shows the side and source line. While the prompt is empty, move with ↑/↓ and choose old or new with ←/→. Typing locks the location. Enter saves and Esc cancels. Clear the text and press Enter to delete.

For Vim-style movement, press `V`, use `j/k` and `h/l`, then press `i` to comment on the endpoint. Press `a` first to reach unchanged lines elsewhere in the file. A replacement can have separate old and new comments. Existing notes that stored both coordinates open on the new side.

Press `I` to browse the current file’s notes. Move with `j/k`, press Enter to jump or `i` to edit. Expand full context if the target is outside the visible patch. Use ALL for notes on files showing a since-viewed diff.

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

In a file with multiple hunks, the bar beside the active hunk is gray when unreviewed and green when viewed. Use `J/K` to move between hunks. Press `m` to mark the active hunk viewed and jump to the next unreviewed hunk, wrapping once. Pressing `m` on a green hunk clears just that mark and stays there. The file tree shows ◐ for partial progress and ✓ when the last outstanding hunk is marked. The cursor stays on that final hunk. Extra lines revealed outside the original hunks can receive notes but cannot mark a hunk.

Press `u` to undo a mark made with `m`, `v` or Space. Undo returns to the affected file or hunk and restores partial progress, including after marking a whole file viewed. It also rolls back a review checkpoint completed by that mark. Press `u` repeatedly to step back. Notes are independent.

Undo keeps up to 32 changes in memory, with separate 4 MiB budgets for previous checkpoint text and mark records. Refreshing successfully, changing stack commits or quitting clears the history. Revy checks the patch identity and saved record before restoring a mark. A changed record or a different patch blocks undo.

Whole-file and hunk marks persist across restarts. Revy remembers exact patches for each path, keeping the most recently marked versions within 1 MiB per path. Returning to a saved patch restores its progress even if you reviewed it in a different comparison.

Use `o` to skip reviewed hunks without changing any marks. It follows the original hunk boundaries even in expanded context. If only the current hunk remains or all hunks are viewed, the footer says so and the pane stays put. Use `O` to move between files.

The footer counts only verified whole files. Space and `O` prioritize known changes, then unread and partially viewed files, wrapping in file order. When only unchecked marks remain, Revy checks batches until it finds work or reports completion. Esc stops the check. A failed save keeps the current file open. Use Ctrl+j/k for ordinary file order.

After another editing pass, press `r` to refresh the file list and check every saved mark. The footer reports viewed, changed, partial and unread files. Press `O` to visit unreviewed changes. New paths start unread. A path that left the comparison no longer contributes to the count.

Revy checks up to 32 tracked paths per Git read. It retries smaller groups above either patch limit and checks renames and untracked files individually. A single oversized patch stays unverified and checking continues with the remaining files. Esc stops verification. Completed batches keep their results and unchecked files retain their dots. If a file changes during a batch, press `r` again. The results describe the patches Git read. Files can change again before the check finishes. Ordinary startup loads only the active patch. Both `r` and its alias `R` load that patch first and then verify saved marks in interruptible batches.

Press `v` to mark the displayed patch viewed or clear its mark everywhere that exact patch appears. A dot means Revy still needs to check saved progress. Once checked, ✓ and ◐ mean an exact whole-file or partial match. A yellow `!` means you marked a different patch in this comparison. Otherwise the file starts unread.

For example, after reviewing a commit, open **All unpushed**. Identical patches keep their marks. A larger combined patch starts unread. Mark it viewed, then add another commit that changes it, and Revy shows `!` in **All unpushed**. The original commit keeps its checkmark. Press `r` or `R` to recheck marks.

Marks from older versions still apply to exact matches. They have no comparison information, so they cannot trigger a change warning on their own.

State is local to the directory you launched from. Opening a subdirectory starts a separate review. Marks persist under `$XDG_STATE_HOME/revy/viewed` on Linux and macOS. An unset, empty or relative base falls back to `~/.local/state`. No marks are sent to a hosting service.

### Review rounds

If a manual refresh finds no changes, press `Esc` to revisit the last displayed patch read-only. Scroll or jump between hunks with `J/K`. Press `Esc` again for the clean screen, `r` to retry or `q` to quit. Watch mode picks up new changes automatically. Empty commits in a stack keep `<` and `>` available.

Press `r` to refresh without switching modes. If the footer shows **ALL**, you already have the full comparison. **ROUND** compares against your last completed review in this session. Opening Revy alone creates no checkpoint.

Finish a working-tree review with Space or `v` and leave Revy open. When every file is marked viewed, Revy keeps the available reviewed text as a checkpoint. After another editing pass, press `r` to refresh and recheck marks, then `d` to switch from the blue **ALL** badge to the amber **ROUND** badge.

In ROUND, checked files stay visible and dimmed. Ctrl+j/k, file-tree movement and cross-file text search skip verified files. Use the file finder to inspect one explicitly. A changed file with a checkpoint shows its previously reviewed text on the left and the latest version on the right. New files and files without usable snapshots show **Full patch**. Space accepts the whole current patch and moves to the next unreviewed file. The checkpoint advances only when every file is reviewed again.

Press `d` (or Esc with no active prompt or search) to return to ALL and restore the active file’s original diff and scroll position. Context expansion, hunk marking and notes use that full diff. The tree, scope totals and final check always cover the current Git comparison. A file that completely disappears from that comparison, such as a reverted edit, has no row in ROUND.

The prototype holds the completed round and the next round in memory. Each set retains up to 128 recent text snapshots, 256 KiB per file and 4 MiB of text total. Only text captured when marking a file viewed in this process is available. Closing Revy discards it. Saved marks survive a restart. Historical comparisons, binary files, symlinks, deletions and files whose bytes differ from Git’s blob have no text snapshot.

## Final review check

Press `F` before finishing. The report shows the comparison, UTC completion time and counts of viewed, changed, partially viewed, unread and unverified files. Scroll with `j/k`. Press Esc to interrupt the check or close the report. The displayed patch, saved marks and notes stay unchanged. Use `r` to refresh and revalidate the review, then `O` to visit unreviewed files.

The check lists the current comparison and reads every patch, including files without marks. It flags new and removed paths, differences from the open patch, moved references and changes detected during the check. It distinguishes binary, mode-only and empty files from failed reads, incomplete hunks and oversized patches. Binary and mode-only changes remain listed even if marked viewed.

Working-tree checks resolve the base at check time and compare it with the last refresh. Historical checks use the pinned commits and check whether local names still resolve to them. Stack checks cover the selected commit and compare the local first-parent list. PR checks use the local base and cached pull ref without contacting the remote. Reopen a stack or PR to update its snapshot.

Results describe local observations during the check. A file or reference can change again. Revy never approves changes automatically.

## Syntax highlighting

The native Blood lexer selects a language by extension. It covers Blood, Rust, Swift, Kotlin, JavaScript and TypeScript, Python, shell, JSON, C-family files, SQL, YAML, TOML and patches. Go uses a dedicated local lexer for keywords, predeclared names, literals and comments. Markdown highlights hash headings, single-backtick code and fenced blocks. A recognized fence language selects its lexer, including Go. Unknown languages get a uniform code color. Zig uses generic highlighting. Other files retain diff colors.

Each pane tracks multiline tokens independently within a hunk. The lexer starts fresh at each hunk because omitted lines can change the language state. A hunk starting inside a comment or string can therefore have inaccurate colors. Inline changes use a stronger background while search matches take precedence.

Only the selected patch retains tokens. The lexer skips rows over 4 KiB per side and stops at 512 KiB of displayed source or 65,536 colored spans per file. These limits affect color only.
