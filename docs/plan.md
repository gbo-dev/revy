# Review plan

**Review the code you ship.** Revy is a fast, local diff viewer for people responsible for the code they ship. As agents take on more implementation work, the reviewer still decides whether a change is ready. Make it cheap to gather the evidence that decision needs.

The opportunity is the **second review**. Imagine reviewing 24 files, leaving two notes and asking an agent for corrections. It edits three files you already read and adds a fourth. When you return, Revy should take you straight to those four files, explain what changed and keep the full comparison within reach.

This is a proposed direction. Prototype the workflow before committing to commands, layouts or storage formats. See [usage](usage.md) for what works today.

## What a reviewer needs to know

1. Did the change accomplish what I asked for?
2. Did anything else change?
3. What do I need to inspect before I can take responsibility for this?
4. What changed since I last looked?

Support different levels of scrutiny in one keyboard-driven interface. Let the reviewer decide how much evidence is enough.

| Review | Starting point | Useful outcome |
| --- | --- | --- |
| Quick pass on a personal project | Overview of scope, size and unexpected files | Spot surprises and open the relevant hunks. |
| Everyday work | Implementation, tests and remaining files | Read, expand context, mark viewed and continue. |
| Critical change to payments, access or infrastructure | Exact endpoints, scope and outstanding checks | Inspect every relevant change and verify the snapshot before signing off. |

A viewed mark records a human action. Revalidation checks whether the patch still matches. Approval remains a human decision.

## Proposed milestones

| Priority | Goal | First useful result |
| --- | --- | --- |
| 1 | Make everyday review easy | Read comfortably beside an agent, see progress and jump to outstanding work. |
| 2 | Make repeat reviews reliable | Return after an edit and find every file that needs another look. |
| 3 | Turn notes into actionable feedback | Hand corrections to any agent and check the next revision against them. |

Protect the [performance budgets](requirements.md) throughout. Prioritize progress, revalidation and responsive rendering over new integrations. The milestones describe useful increments and can overlap.

## 1. Everyday review

### Show progress and the next action

Build on file and hunk marks. Show overall progress in the tree title or footer, including on narrow terminals where the tree is hidden. Keep partial, unread, pending verification and changed files distinguishable. Never count an unchecked saved mark as verified.

```text
 Files                         18/24 viewed
 ▾ src
   ✓   M  application.go
   !   M  permissions.go
   ◐   M  server.go
       A  validation.go
```

Teach the shortest loop first. Scroll with `j/k`, jump hunks with `J/K`, expand with Enter and use Space to mark viewed and continue. Offer a single action to visit the next outstanding file, prioritizing changed files. Preserve ordinary file navigation and make the end of the queue explicit.

### Give the code room

- Prototype a unified diff on narrow terminals, side-by-side without the tree at medium widths and both panes with the tree on wide screens. Choose by usable source width after gutters. Respect explicit layout choices and keep soft wrapping available.
- Try the same real patch at 80, 120 and 160 columns, including a split terminal beside an agent. Check whether the changed tokens are visible and the target source line survives resize, wrapping and layout changes.
- Keep the borderless default. Emphasize changed tokens, keep context legible and make pane focus, additions, deletions and review state clear without color in both themes. Try a quieter missing-side fill in place of repeated slashes. Mark clipped edges.
- Separate disconnected hunks with a compact count such as `42 unchanged lines`. Let Enter reveal nearby context. Consider showing the useful function or section name from Git's hunk header.
- Give the footer a clear order. Show the comparison and path, then progress, live changes and the most useful action. Drop redundant mode labels before clipping the filename or hiding a warning.

```text
main  README.md  +5 −4             1/2 hunks     8/23 viewed     ? help
main  README.md  +5 −4          ● watching    2 changed    8/23 viewed
```

Group help by navigation, review, context and layout. Make every entry reachable on short screens. Keep file finding, search, editor handoff, help and quit easy to discover.

### Make scope easy to inspect

Extend the existing aggregate totals with a one-key overview. Group source, tests, dependencies, configuration, migrations and infrastructure. Show new and deleted files and jump from a group to its files. Preserve incomplete-count indicators. Explore bounded rename detection so moves are easier to distinguish from rewrites.

Later, try optional expected paths such as `revy --expect 'src/auth/**' --expect 'tests/auth/**'`. Surface files outside that scope and keep them visible. Avoid automatic risk scores or approval based on a path.

## 2. Repeat review

### Revalidate saved progress

Today a saved mark becomes pending on refresh. Opening that file checks its fingerprint. In a long review, finding changed files can mean reopening every file.

Keep the first frame lazy. Prototype an explicit, cancellable check of saved marks first. Consider bounded idle work only if it improves the experience without periodic Git polling. Prioritize foreground input, discard results from older comparisons and leave cancelled or failed checks visibly unresolved.

Test the 24-file example above. The reviewer should find the three changed files and one addition without reopening the other 21. Also exercise removals, renames, partially read patches and a second edit during verification.

### Keep the displayed version stable

- In watch mode, try holding the patch under the reader while the tree updates. Offer `File updated · r to load latest`. A mark must apply only to the version actually displayed.
- PR snapshots already hold fixed commit IDs. Consider resolving moving historical endpoints once per snapshot and making refresh the explicit transition. Show which base and head were compared.
- Offer a final check for moved references, worktree edits, missing or failed reads and unverified marks. Report what was checked and when. A working tree can change again during or after the check.
- Distinguish binary and mode-only changes from unavailable, oversized or truncated content. Keep limitations visible in the completion summary.

### Compare with the last viewed version

First test whether a changed indicator and direct navigation are sufficient. If reviewers still reread large patches, prototype switching between the full comparison and changes since the last view. Label the active baseline clearly.

A fingerprint detects a change but cannot recover earlier text. Start with a bounded in-memory checkpoint for the running review. Evaluate retention, privacy and memory cost before considering persistence. If a checkpoint was evicted or never existed, say so and keep the full comparison available. Leave no daemon or watcher running after exit.

## 3. Feedback for agents

Build on [local line notes](usage.md#local-notes). Let reviewers collect notes across files, inspect them together and export selected feedback as Markdown. Consider JSON if tools need structured input. A possible `revy feedback` output follows.

```markdown
## Review feedback

### src/auth/session.go:84

Preserve the previous rejection behavior for expired sessions.
Add a regression test for expiry during refresh.
```

Keep the revision or patch identity, path, side and source line with each note. Surface outdated notes when a patch changes. Require an explicit decision before moving a note to another line or publishing it. Keep export local and let the reviewer choose what to share.

PR snapshots currently support GitHub-style pull refs on origin and local notes. Defer remote publishing. Keep provider-specific behavior outside the renderer and credentials outside Revy.

## Safety and performance

Preserve the [local review pipeline](adr/local-review.md). Keep literal Git paths, disabled external diff and text conversion, escaped terminal controls, explicit editor handoff, atomic viewed marks and recovery to the last usable review. Keep source text out of persisted progress fingerprints.

- Bound ordinary patch reads as well as expanded context. Give oversized files an explicit state and a way to inspect them safely. Avoid silently dropping content.
- Drain Git stdout and stderr fairly. Test a helper that fills stderr while stdout stays open. Ensure cancellation still works during continuous output.
- Extend benchmarks to large file counts, oversized generated files, sustained agent edits and repeated review cycles. Measure revalidation CPU and memory separately from startup. Retain the existing startup, scrolling, CPU, memory, executable size, allocation and idle gates.
- Test source coordinates across wrapping, context, unified layouts, search, notes and editor handoff. Keep the same source model across renderers.

## Limitations

Patch parsing and syntax highlighting run on the UI thread. Long lines clip unless wrapping is enabled, renames appear as removal and addition, and unrelated replacements can pair by position. Syntax state starts fresh at each hunk. Git metadata changes alone require manual refresh.

## Formal verification after the core features settle

Start with refresh and selection. Model small sequences of moves, edits, file removal, reordering and refresh failures. A surviving path stays selected, an empty review has no active row, and a failed refresh preserves the last usable review.

Extend the model only where a sequence can silently lose work or misrepresent review progress.

| When ready | Property to check |
| --- | --- |
| Cancellable Git reads and search | A late or cancelled result cannot replace a newer selection or comparison. |
| Progress across files and revisions | Viewing one file cannot acknowledge another. A failed save cannot advance progress. Extend the [existing single-file model](../viewed_model.blood). |
| Remote drafts | A changed revision or missing anchor cannot silently move a comment to another side or line. |

Use generated patch examples for source coordinates and terminal escaping. Keep real Git, editor handoff and watcher behavior in terminal tests. Measure resource limits with the benchmark. These checks cover behavior outside the state models.

## Repository and first impression

Lead the README with the reason to try Revy. A possible opening follows.

> **Review the code you ship.**
>
> Follow changes as your agent works, inspect them side by side and keep track of what you've reviewed, all in your terminal.

Show a real screenshot of a readable Go change with inline edits, compact folders and review marks. Once repeat review works, record an agent changing a viewed file and the reviewer finding it again.

Keep the README short. Show `revy`, `revy --watch`, `revy main...@` and `revy show`, the shortest install path and the essential review keys. Link to usage, configuration and measured performance. Consider prebuilt releases for Arch Linux and macOS so trying Revy requires only Git and the executable. Clarify licensing before wider distribution.

Keep the implementation easy to navigate. Share pseudo-terminal helpers under `tests/` and consider moving performance tooling to `benchmarks/`. Group application files under `src/` only if the pinned compiler supports that layout without extra build machinery. Keep the package manifest and lock together, the viewed-state model near its implementation and durable decisions in [ADRs](README.md). Extract input dispatch as interactions grow.

## Scope

Favor a small independent review tool. Defer embedded chat, bundled models, automatic approval, project management, staging and committing, a plugin system, elaborate configuration and a semantic diff engine. Reconsider them only when a concrete review problem justifies their build, runtime and maintenance costs.
