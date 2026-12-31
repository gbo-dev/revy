# Revy glossary

![Revy showing the file tree, Old and New panes, and footer](assets/revy.png)

## On screen

| Term | Where to look |
| --- | --- |
| File tree | The left sidebar under `[1] Files`. It shows paths, Git status and review marks. |
| Diff panes | **Old** and **New** show the two sides of the change. Unified view combines them in one pane. |
| Gutter | The strip beside the code that contains source line numbers. |
| Hunk bar | The vertical line at the outer edge of each active hunk’s gutter. Gray means unread and green means viewed. |
| Hunk counter | `Hunk 1/2` means the first of two hunks is active. Move between them with `J` and `K`. |
| Inline highlight | The stronger tint behind the exact text that changed, such as `5` and `10` on line 6. |
| Footer | The bottom row showing the current file, progress and shortcuts. |
| Mode badge | The colored `ALL` or `ROUND` label at the start of the footer. |
| Branch badge | The branch name beside the mode badge, here `main`. |

## During review

A **comparison** is the set of changes you chose to review. A **patch** is one file’s changes. A **hunk** groups nearby changes with surrounding unchanged lines, called **context**.

A [viewed mark](usage.md#viewed-files) records progress on an exact patch. A partially viewed file has some hunks marked. A changed file has a different patch than the one you marked in this comparison.

A [review round](usage.md#review-rounds) ends when you mark every file viewed. **ALL** shows the full comparison. **ROUND** shows edits since the last completed round where Revy still has the earlier text.
