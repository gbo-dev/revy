# Use the destination path as the identity of a rename

Enable Git rename detection for the inventory with `--find-renames=50% -l200`. Read both NUL-delimited paths from the raw and numstat records. Preserve the destination as the file identity for navigation, editor handoff and state lookup.

Read each rename separately with both literal paths. Validate the raw path pair before accepting the patch, including during context expansion and verification. This avoids changing pairings when the batch contains duplicate content. For a pure move Git can omit the patch index line, so include the full raw metadata in the fingerprint to distinguish changes in object identity and mode. Keep rename detection off for ordinary reads and batches so Git cannot regroup unmatched additions and deletions.
