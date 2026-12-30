# Local review pipeline

Use Git to list changes and generate the patch for the active file. This keeps Git semantics and avoids linking a second Git implementation. Each Git read owns a process group so cancellation stops helpers too. Check for input while reading stdout and waiting for exit. Send unused stderr directly to the null device so a noisy helper cannot block on diagnostics or grow a capture buffer. Git exit status determines success. Publish a patch only after a successful read so cancellation cannot pair a new filename with the previous diff.

Ordinary startup borrows the terminal descriptors during discovery. Enter raw mode and allocate the full grid when a review is ready, or when a Git read takes 100 ms and needs a cancellable progress frame. A fast clean launch writes only `No changes`. Watch mode enters immediately because an empty review remains interactive.

Project each hunk into rows carrying old and new source coordinates. Keep the terminal and editor separate from patch parsing. Editor handoff releases the terminal and restores the review by path and source line. Highlighting consumes sanitized source and has a fixed budget per patch.

Keep this implementation while it meets the [requirements](../requirements.md). If a different language becomes worthwhile, carry the terminal workloads and behavioral checks across. Compare the same interactions before replacing working code.

## Repository and service boundaries

Git owns object storage, revision resolution, worktree discovery and diff generation. Use machine-readable CLI output and literal paths. Avoid reading Git's private files. For saved marks, combine literal tracked paths with `--raw -z --patch --full-index`. Match the NUL-delimited path records to patch sections in Git output order. Hash the exact patch bytes used by individual reads without projecting or highlighting the batch. Reject missing, extra or duplicate sections. Check worktree metadata before and after the batch and publish its marks together. This detects edits during a read without claiming an atomic snapshot of the whole review.

Keep credentials and TLS outside the viewer. Use authenticated provider clients for future remote adapters. Revisit this boundary before introducing any direct networking. Blood's [security policy](https://github.com/anomalyco/blood/blob/dev/.github/SECURITY.md) documents the current limitations.

## Rename detection

Enable Git rename detection for the inventory with `--find-renames=50% -l200`. Read both NUL-delimited paths from the raw and numstat records. Preserve the destination as the file identity for navigation, editor handoff and state lookup.

Read each rename separately with both literal paths. Validate the raw path pair before accepting the patch, including during context expansion and verification. This avoids changing pairings when the batch contains duplicate content. For a pure move Git can omit the patch index line, so include the full raw metadata in the fingerprint to distinguish changes in object identity and mode. Keep rename detection off for ordinary reads and batches so Git cannot regroup unmatched additions and deletions.

## Local progress

Use the [XDG state directory](https://specifications.freedesktop.org/basedir/latest/) on both supported platforms. Keep one atomically replaced history per working directory and relative path. Cap it at 1 MiB, newest marks first. Store a BLAKE3 fingerprint of Git's full-index patch, never the source text. This is a local cache comparison with no authentication or security role. Check marks when patches load to preserve lazy loading. A change to Git's patch formatting may require reviewing a file again.

Match whole-file and partial marks across comparisons by exact patch. Only explicit mark edits establish a baseline for change warnings. Track working trees by requested base, commits by resolved ID, ranges by requested endpoints, PRs by number and base, and All unpushed by branch and upstream. Preserve older patches without a baseline, including legacy records. Undo checks and restores the entire path history.

## Refresh

Watch mode uses Blood's recursive inotify backend on Linux and FSEvents on macOS. Attach before loading so changes during startup can trigger another refresh. Check the coalesced event queue every 150 ms while waiting for input. Only rerun Git on events, overflow or explicit refresh. An ordinary review has no watcher or periodic timer.

Build the replacement review separately. Keep the selected path and closest working-tree line when available. Keep the last snapshot on Git failure. Empty comparisons remain navigable in watch mode so a new change can restart review.

For watch events with an open patch, build the inventory separately and compare the incoming patch fingerprint without projecting new rows. Keep the existing source rows, tokens, viewport, context and patch identity until an explicit transition. Track the displayed mark separately when the tree has a newer version. A missing path occupies a temporary final slot until another patch opens or the user refreshes.

For historical comparisons, retain the requested revision expression separately from the commit IDs used for Git reads. Resolve the names on a candidate review before listing its files. Publish that review only after loading it successfully. PR and stack endpoints remain fixed for the session.
