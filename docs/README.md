# Revy documentation

## Using Revy

- [Installation](installation.md) covers building from source, trying a clean checkout and installing the executable.
- [Usage and keyboard shortcuts](usage.md) covers working trees, commits, stacks and pull requests.
- [Configuration](configuration.md) explains pane sizes, themes, wrapping and external editors.

For a first pass, open the [scope overview](usage.md#scope-overview), inspect the diff and [mark files viewed](usage.md#viewed-files). During another editing pass, [follow live changes](usage.md#reading-during-live-edits). Before you finish, run the [final review check](usage.md#final-review-check).

## Development

Start with [contributing](../CONTRIBUTING.md). The [requirements](requirements.md) describe performance measurements and verification coverage. The [plan](plan.md) collects proposals for future work.

| Decision | Consequence |
| --- | --- |
| [Local review pipeline](adr/local-review.md) | Load one patch at a time and keep source coordinates independent of screen layout. |
| [Go highlighting](adr/go.md) | Recognize Go syntax without a Go runtime dependency. |
| [Language choice](adr/language.md) | Build with Blood and revisit the choice against explicit criteria. |
