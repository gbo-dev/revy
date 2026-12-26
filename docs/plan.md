# Review plan

## Next

- Preserve viewed progress across sessions and flag files that changed since review.
- Search across changes and jump to a file by name without blocking navigation.
- Make expensive Git reads cancellable and keep the last usable review on failure.

## Limitations

Git reads are synchronous. Long lines clip, renames appear as removal and addition, and unrelated replacements can pair by position. Syntax state starts fresh at each hunk. External changes require a restart or editor round trip.

## Deferred

Add remote review adapters after local review works well. Anchor drafts to a revision, side and line, and surface outdated comments before publishing. Keep provider-specific behavior outside the renderer.
