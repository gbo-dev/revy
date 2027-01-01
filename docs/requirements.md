# Review requirements

Run `just verify` on an idle machine with Python 3 and a warm filesystem cache. The [benchmark](../tests/perf.py) enforces the limits below. For reference, the [README measurements](../README.md#performance) used an AMD Ryzen 7 5800X on Arch Linux with Blood 0.0.25.

| Metric | Limit |
| --- | ---: |
| First useful frame, median of five launches | 50 ms |
| Scroll response, p99 of 200 keys | 4 ms |
| CPU time, 200 keys plus launch, two file switches and shutdown | 150 ms |
| Peak resident memory | 24 MiB |
| Idle terminal writes over one second | 0 |
| Executable | 2 MiB |

Each workload (plain text, Rust and Go) replaces 2,000 lines and adds 31 untracked files in a 120 × 36 terminal. Launch includes Git and ends at the footer. Scroll latency ends at the first response byte. CPU and peak RSS use OS child accounting and may include Git descendants. The event loop must block while idle.

## Repeat reviews

`just repeat-perf` measures refresh through the completed status line. On Linux and macOS it also samples viewer CPU including reaped children and current viewer RSS. Timings and memory here are diagnostic.

| Workload | Required behavior |
| --- | --- |
| 20 atomic saves, 50 ms apart | Watch mode holds the open patch until refresh loads the last edit. Avoid periodic Git polling. |
| 64 reviewed files, 1,000 new paths and eight rounds of edits | Report exact viewed, changed, partial and unread counts after each round. |
| Final edit over 8 MiB | Report the oversized patch separately. |

## Example run

The macOS run used Revy `01e8892` with Blood 0.0.23 → 0.0.25 and matching locked packages. Each cell compares medians of three runs. The CPU model is unknown.

| Fixture | Median launch (ms) | Scroll p99 (ms) | CPU (ms) | Peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: |
| Plain text | 18.74 → 22.83 | 0.693 → 0.295 | 64.9 → 67.9 | 5.92 → 5.92 |
| Rust | 20.66 → 21.48 | 0.287 → 0.294 | 58.3 → 72.2 | 5.95 → 5.97 |
| Go | 21.49 → 20.95 | 0.235 → 0.389 | 77.3 → 79.3 | 5.97 → 5.97 |

The executable shrank from 1.664 to 1.601 MiB. Both builds passed the idle output check.

## Verification scope

`blood check` verifies types, ownership and service requirements. `blood test` exercises behavior. Navigation must allocate **zero heap objects** per motion, excluding drawing and Git. The test tries each motion from every file, row and pending prefix in a small review.

Blood’s model checker explores all reachable sequences within each finite model. Only a proof passes.

| Model | Scope | What must hold |
| --- | --- | --- |
| [Viewed state](../src/viewed_model.blood) | One path, two patches, restarts and switches between full and since-viewed diffs | Current and archived marks match. Stale results preserve the full patch. Switching back restores position. Marks always identify the full patch. |
| [Progress](../src/progress_model.blood) | Two paths sharing a basename, two revisions and two hunks each. 11,408 states, 91,264 transitions. | Stored and visible marks match independent records. Failed saves preserve the cursor and checkpoint without adding undo history. |
| [Refresh](../src/refresh_model.blood) | Zero to two files, reordering, renames, edits and failed reads | Follow surviving paths and rename destinations. Empty reviews have no rows. Failure preserves the list, selection and row. |
| [Cancellation](../src/cancel_model.blood) | Two files and comparisons. 44 states, 176 transitions. | Cancelled results stay discarded after navigation. Input supersedes search and remains queued during foreground refresh. |

The persistence models assume one writer, distinct fingerprints and successful reads. Progress also tests failed atomic renames and removals. Viewed state assumes captured checkpoints survive until restart. Separate tests cover capture and eviction.

Use real Git repositories and pseudo-terminals to check source coordinates, control escaping, editor handoff, marks, live refresh and [cancellation](../tests/cancel_test.py), including noisy helpers and process cleanup. See the [verification plan](plan.md#formal-verification-after-the-core-features-settle).
