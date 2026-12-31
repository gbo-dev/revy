# Revy documentation

[Build and install Revy](installation.md) · [Commands and shortcuts](usage.md) · [Configure the viewer](configuration.md) · [Glossary](glossary.md)

## Review a change

1. **Choose a comparison.** Run `revy` for local edits or `revy show` for the latest commit. See [comparison commands](usage.md#reviewing-git-changes) for branches, stacks and pull requests.
2. **Find a starting point.** Press `S` for the [scope overview](usage.md#scope-overview), `f` to find a file or `/` to [search across patches](usage.md#finding-changes).
3. **Read and annotate.** Scroll with `j/k`, jump between hunks with `J/K` and press Enter for [more context](usage.md#context). Press `i` to [leave a note](usage.md#local-notes) and `b` to [copy or print feedback](usage.md#review-feedback).
4. **Save progress.** Mark a hunk with `m` or a file with Space. Press `u` to undo a mark. [Saved marks](usage.md#viewed-files) apply to the exact patch and survive a restart.
5. **Check the result.** Press `F` for a [read-only report](usage.md#final-review-check). If files changed, refresh with `r` and press `O` to visit the next unreviewed file.

## Follow another editing pass

Start `revy --watch` before editing. When **File updated** appears, finish reading the open patch and press `r` to [load the latest version](usage.md#reading-during-live-edits).

To compare successive edits, finish marking all files viewed and keep Revy open. After the next edits, press `r` then `d` to see [changes since the last completed round](usage.md#review-rounds). Revy shows the full patch when it has no saved text for a file. Closing the viewer discards the round snapshots.

## Development

Start with [contributing](../CONTRIBUTING.md) and the [architecture overview](architecture.md). The [requirements](requirements.md) describe performance measurements and verification coverage. The [plan](plan.md) collects proposals for future work.

| Decision | Consequence |
| --- | --- |
| [Git CLI](adr/git-cli.md) | Use Git to discover changes and read patches on demand. |
| [Patch projection](adr/patch-projection.md) | Keep source coordinates independent of screen layout. |
| [Rename detection](adr/rename-detection.md) | Navigate by destination and verify both paths. |
| [Review state](adr/review-state.md) | Reuse marks for identical patches across comparisons. |
| [Live refresh](adr/live-refresh.md) | Keep the open patch stable during edits. |
| [Go highlighting](adr/go-highlighting.md) | Recognize Go syntax without a Go runtime dependency. |
| [Language choice](adr/language.md) | Build with Blood and revisit the choice against explicit criteria. |
