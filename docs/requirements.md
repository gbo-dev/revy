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

Navigation must allocate zero heap objects during state transitions. Blood enforces this budget in the test wrapper. Test navigation across every file, row, pending prefix and supported motion in a small review. Check patch projection, control escaping and real terminal output. These bounded checks leave larger inputs and external Git behavior outside the model. See the [verification plan](plan.md#formal-verification-after-the-core-features-settle) for future model checks.

## Example run

On macOS 27.3 with Blood 0.0.23 and Git 2.54.0, a local `just perf` run measured the following. Timings depend on the machine, Git configuration and filesystem cache. Run the benchmark locally to compare changes.

| Fixture | Median launch | Scroll p99 | CPU | Peak RSS |
| --- | ---: | ---: | ---: | ---: |
| Plain text | 24.3 ms | 0.21 ms | 60.5 ms | 5.89 MiB |
| Rust | 25.4 ms | 0.25 ms | 80.4 ms | 5.97 MiB |
| Go | 25.6 ms | 0.22 ms | 97.8 ms | 5.97 MiB |

The release executable was 1.62 MiB. All three fixtures passed the idle output check.

## Verification scope

`blood check` checks types, ownership and service requirements. `blood test` exercises selected behavior. The navigation test enumerates single-step transitions over a finite fixture, including the pending prefix, and enforces `@budget(max_heap_allocs: 0)` while each motion runs. This budget excludes drawing and Git. These navigation tests cover single steps.

[Viewed-state verification](../src/viewed_model.blood) uses Blood’s model checker to exhaust reachable sequences of loads, replacements, toggles and restarts for one path and two patch identities. It runs the actual persistence functions against an in-memory filesystem and compares their results with the last acknowledged identity. The model also switches between a two-row full patch and a one-row since-viewed diff. It checks that stale comparisons leave the full patch intact, toggling back restores the cursor and scroll position, and marking viewed from either view saves the full patch identity. It assumes an available checkpoint after a successful mark until restart, and supplies synthetic Git responses. Snapshot capture, eviction and real Git reads have separate tests. Only a proved result passes. This scope assumes successful filesystem operations, distinct fingerprints and one writer.

[Refresh verification](../src/refresh_model.blood) explores arbitrary sequences of navigation, edits, failed refreshes and inventory changes. The model uses the viewer’s navigation, selection and refresh publication functions. It covers empty, one-file and two-file inventories, both file orders, a rename and two versions of a single row. It checks that a surviving path stays selected, a renamed file follows its destination, an empty inventory has no rows and a failed refresh retains the previous inventory, selection and row. It models failure as an absent candidate. Git failures, multi-line positioning and terminal behavior remain integration tests.

Pseudo-terminal tests drive the built executable against disposable Git repositories. They cover editor handoff, viewed marks, Git comparisons and live refresh. The performance workloads measure ordinary reviews. Watch mode can wake to drain native events but must avoid periodic Git polling.
