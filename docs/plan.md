# Review plan

## Next

- Show changes since the last viewed version. Fingerprints detect a change but cannot reconstruct the previous text.
- Search across changes and jump to a file by name without blocking navigation.
- Make expensive Git reads cancellable and keep the last usable review on failure.

## Limitations

Git reads are synchronous. Long lines clip, renames appear as removal and addition, and unrelated replacements can pair by position. Syntax state starts fresh at each hunk. Git metadata changes alone require manual refresh.

## Deferred

Add remote review adapters after local review works well. Anchor drafts to a revision, side and line, and surface outdated comments before publishing. Keep provider-specific behavior outside the renderer.
