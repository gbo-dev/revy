# Review plan

## Limitations

Patch parsing and syntax highlighting run on the UI thread. Long lines clip unless wrapping is enabled, renames appear as removal and addition, and unrelated replacements can pair by position. Syntax state starts fresh at each hunk. Git metadata changes alone require manual refresh.

## Formal verification after the core features settle

Start with refresh and selection. Model small sequences of moves, edits, file removal, reordering and refresh failures. A surviving path stays selected, an empty review has no active row, and a failed refresh preserves the last usable review.

Extend the model only where a sequence can silently lose work or misrepresent review progress.

| When ready | Property to check |
| --- | --- |
| Cancellable Git reads and search | A late or cancelled result cannot replace a newer selection or comparison. |
| Progress across files and revisions | Viewing one file cannot acknowledge another. A failed save cannot advance progress. Extend the [existing single-file model](../viewed_model.blood). |
| Remote drafts | A changed revision or missing anchor cannot silently move a comment to another side or line. |

Use generated patch examples for source coordinates and terminal escaping. Keep real Git, editor handoff and watcher behavior in terminal tests. Measure resource limits with the benchmark. These checks cover behavior outside the state models.

## Deferred

Revisit showing changes since the last view if the changed indicator proves insufficient. A fingerprint detects a change but cannot recover earlier text. Decide whether retaining source is worth the privacy and memory cost, how long to keep it and what to show when it is unavailable. Keep all work within the running review. No daemon or background watcher after exit.

PR snapshots currently support GitHub-style pull refs on origin and local notes. Remote publishing remains deferred. Anchor drafts to a revision, side and line, and surface outdated comments before publishing. Keep provider-specific behavior outside the renderer.
