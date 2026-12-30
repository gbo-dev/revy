# Review requirements

Keep the interactive review local and responsive. Use Git for change discovery and patch generation. Preserve both source coordinates, escape terminal controls and keep inline change emphasis visible.

Fast startup makes short reviews worthwhile. Scrolling should keep up with held keys, and an open review should leave CPU and memory available for the editor and build.

Run `just verify` on an otherwise idle development machine with Python 3 and a warm filesystem cache. The [benchmark](../tests/perf.py) enforces these limits. A failure deserves investigation before changing a budget.

| Metric | Limit |
| --- | ---: |
| First useful frame, median of five launches | 50 ms |
| Scroll response, p99 of 200 keys | 4 ms |
| CPU time, 200 keys plus launch, two file switches and shutdown | 150 ms |
| Peak resident memory | 24 MiB |
| Idle terminal writes over one second | 0 |
| Executable | 2 MiB |

The harness runs plain text, Rust and Go separately. Each uses a 120 by 36 terminal, a 2,000-line replacement and 31 untracked files. Launch includes Git and ends at the footer. Scroll latency ends at the first response byte. CPU and peak RSS use the operating system's child resource accounting for the viewer, which may include Git descendants. Idle output checks for redraws. The event loop must block while idle.

`just repeat-perf` measures an explicit refresh separately from startup. A watch session holds the active patch through 20 atomic saves at 50 ms intervals and reloads the final edit on refresh. A separate session marks 64 tracked files, adds 1,000 untracked paths, then rewrites a growing subset of reviewed files over eight rounds. Each round must report the exact viewed, changed, partial and unread counts. A final edit exceeds the 8 MiB patch limit and must be reported separately. The harness measures refresh through the completed status line. It samples viewer CPU including reaped children and current viewer RSS at completion on macOS and Linux. These samples are diagnostic, not peak memory or additional timing gates.

Navigation must allocate zero heap objects during state transitions. Blood enforces this budget in the test wrapper. Test navigation across every file, row, pending prefix and supported motion in a small review. Check patch projection, control escaping and real terminal output. These bounded checks leave larger inputs and external Git behavior outside the model. See the [verification plan](plan.md#formal-verification-after-the-core-features-settle) for future model checks.

## Example run

On macOS, the same Revy revision (`01e8892`) was built against two Blood releases and their matching locked packages. Each cell gives the median of three benchmark runs, ordered 0.0.23 → 0.0.25. Timings vary with machine load and filesystem cache.

| Fixture | Median launch (ms) | Scroll p99 (ms) | CPU (ms) | Peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: |
| Plain text | 18.74 → 22.83 | 0.693 → 0.295 | 64.9 → 67.9 | 5.92 → 5.92 |
| Rust | 20.66 → 21.48 | 0.287 → 0.294 | 58.3 → 72.2 | 5.95 → 5.97 |
| Go | 21.49 → 20.95 | 0.235 → 0.389 | 77.3 → 79.3 | 5.97 → 5.97 |

The executable shrank from 1.664 to 1.601 MiB. Both builds passed the idle output check.

## Verification scope

`blood check` checks types, ownership and service requirements. `blood test` exercises selected behavior. The navigation test enumerates single-step transitions over a finite fixture, including the pending prefix, and enforces `@budget(max_heap_allocs: 0)` while each motion runs. This budget excludes drawing and Git. These navigation tests cover single steps.

[Viewed-state verification](../src/viewed_model.blood) uses Blood’s model checker to exhaust reachable sequences of loads, replacements, toggles and restarts for one path and two patch identities. It runs the actual persistence functions against an in-memory filesystem and compares their results with both current and archived marks. The model also switches between a two-row full patch and a one-row since-viewed diff. It checks that stale comparisons leave the full patch intact, toggling back restores the cursor and scroll position, and marking viewed from either view saves the full patch identity. It assumes an available checkpoint after a successful mark until restart, and supplies synthetic Git responses. Snapshot capture, eviction and real Git reads have separate tests. Only a proved result passes. This scope assumes successful filesystem operations, distinct fingerprints and one writer.

[Multi-file progress verification](../src/progress_model.blood) explores 11,408 states and 91,264 transitions. Two paths share a basename and can have identical patches. Each has two revisions and two hunks. The model switches files, replaces the selected revision, restarts, toggles whole files or individual hunks and injects failures at atomic rename and removal. After every step it checks both stored records and visible marks against independent bit masks for each path and revision. It also checks the active patch and hunk progress. Failed saves must leave the cursor and prior checkpoint in place and add no undo entry.

The proof covers arbitrary sequences within this finite model. It assumes one writer, distinct patch fingerprints and successful reads. Each step reconstructs the previously verified records in memory. Concurrent writers, actual Git output and operating system failures remain integration concerns.

[Refresh verification](../src/refresh_model.blood) explores arbitrary sequences of navigation, edits, failed refreshes and inventory changes. The model uses the viewer’s navigation, selection and refresh publication functions. It covers empty, one-file and two-file inventories, both file orders, a rename and two versions of a single row. It checks that a surviving path stays selected, a renamed file follows its destination, an empty inventory has no rows and a failed refresh retains the previous inventory, selection and row. It models failure as an absent candidate. Git failures, multi-line positioning and terminal behavior remain integration tests.

Pseudo-terminal tests drive the built executable against disposable Git repositories. They cover editor handoff, viewed marks, Git comparisons and live refresh. The performance workloads measure ordinary reviews. Watch mode can wake to drain native events but must avoid periodic Git polling.

[Cancellation verification](../src/cancel_model.blood) explores 44 states and 176 transitions across two files and two comparisons. It exercises the input decision and publication functions for refreshes and cross-file search hits. The model retains a cancelled response and offers it again after selection or comparison changes. A stopped read must stay stopped. Ordinary input supersedes a search and stays queued for a foreground refresh.

The event loop consumes Git results serially. The model uses synthetic successful patches and failed reads. It assumes decoded key events and excludes process scheduling, terminal timing and cleanup. The [terminal tests](../tests/cancel_test.py) cover stalled and noisy helpers, process-group cleanup, replacement input and cancellation during the second read of a round switch.
