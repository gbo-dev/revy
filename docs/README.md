# Revy documentation

[Install Revy](installation.md) and run `revy` from your repository. Use the [glossary](glossary.md) to identify parts of the screen and [configuration](configuration.md) to adjust the layout and editor.

## Review a change

| Task | Start here |
| --- | --- |
| [Choose a comparison](usage.md#reviewing-git-changes) | `revy` for local edits or `revy show` for the latest commit. |
| Find changes | `S` for [scope](usage.md#scope-overview), `f` for files or `/` to [search patches](usage.md#finding-changes). |
| [Read the diff](usage.md#context) | Scroll with `j/k`, jump between hunks with `J/K` and expand with Enter. |
| Leave feedback | `i` to [add a note](usage.md#local-notes), `b` to [copy or print notes](usage.md#review-feedback). |
| [Save progress](usage.md#viewed-files) | `m` for a hunk, Space for a file and `u` to undo. |
| [Check the result](usage.md#final-review-check) | `F` for a report, `r` to refresh and `O` for the next unreviewed file. |

Press `?` for [keyboard shortcuts](usage.md#keyboard-shortcuts).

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
