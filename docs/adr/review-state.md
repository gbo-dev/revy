# Reuse marks only for an exact patch

Use the [XDG state directory](https://specifications.freedesktop.org/basedir/latest/) on both supported platforms. Keep one atomically replaced history per working directory and relative path. Cap it at 1 MiB, newest marks first. Store a BLAKE3 fingerprint of Git's full-index patch, never the source text. This is a local cache comparison with no authentication or security role. Check marks when patches load to preserve lazy loading. A change to Git's patch formatting may require reviewing a file again.

Match whole-file and partial marks across comparisons by exact patch. Only explicit mark edits establish a baseline for change warnings. Track working trees by requested base, commits by resolved ID, ranges by requested endpoints, PRs by number and base, and All unpushed by branch and upstream. Preserve older patches without a baseline, including legacy records. Undo checks and restores the entire path history.

## Verify saved marks in batches

For saved marks, combine literal tracked paths with `--raw -z --patch --full-index`. Match the NUL-delimited path records to patch sections in Git output order. Hash the exact patch bytes used by individual reads without projecting or highlighting the batch. Reject missing, extra or duplicate sections. Check worktree metadata before and after the batch and publish its marks together. This detects edits during a read without claiming an atomic snapshot of the whole review.
