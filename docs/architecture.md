# Revy architecture

Revy is a local terminal application written in [Blood](adr/language.md). A [review](../src/review.blood) holds the chosen comparison, a list of changed files and the patch the reader has open. The [event loop](../src/main.blood) handles keyboard input, Git results and filesystem notifications.

## Open a comparison

[Command-line options](../src/cli.blood) or the [status picker](../src/status.blood) select a comparison. The [Git CLI](adr/git-cli.md) resolves revisions and lists changed files. Revy loads the selected patch on demand so startup work stays small on large branches. A [rename](adr/rename-detection.md) retains both paths, with the destination used for navigation.

During discovery Revy borrows the terminal descriptors. It enters raw mode and allocates the grid according to the launch path.

| Launch | First display |
| --- | --- |
| Fast, clean checkout | Print `No changes` and exit without allocating the grid. |
| Changes found | Open the review when ready. |
| Git read reaches 100 ms | Show cancellable progress. |
| Watch mode | Open immediately, even when clean. |

## Display a file

Revy [projects the patch into rows](adr/patch-projection.md) with separate old and new line numbers. [Highlighting](../src/highlight.blood) adds token colors using Blood’s syntax package or a [local Go lexer](adr/go-highlighting.md). The [renderer](../src/view.blood) lays out the file tree, gutters, code and footer. Changing pane widths or wrapping leaves source coordinates intact.

## Review another edit

[Saved marks](adr/review-state.md) identify exact patches. [Notes](../src/notes.blood) also record the side and source line. When the working tree changes, [watch mode](adr/live-refresh.md) can update the file list while the reader finishes the displayed patch.

An explicit refresh loads the latest version. After a completed review, [round mode](../src/since.blood) can compare it against text kept in memory for this session. The [final check](../src/final_check.blood) verifies the full comparison even in round mode.

See the [requirements](requirements.md) for performance budgets and test coverage.
