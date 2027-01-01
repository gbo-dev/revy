# Review plan

Revy should make the **second review** easy. Say you reviewed 24 files and left two notes. An agent edits three of those files and adds a fourth. Revy should take you to those four files, show what changed and keep the full comparison within reach.

Prototype these proposals before choosing commands, layouts or storage formats. See [usage](usage.md) for current behavior.

## What a reviewer needs to know

Did the change meet the request? What else changed, especially since the last pass? What still needs inspection?

| Review | Starting point | Useful outcome |
| --- | --- | --- |
| Quick pass on a personal project | Overview of scope, size and unexpected files | Spot surprises and open the relevant hunks. |
| Everyday work | Implementation, tests and remaining files | Read, expand context, mark viewed and continue. |
| Critical change to payments, access or infrastructure | Exact endpoints, scope and outstanding checks | Inspect every relevant change and verify the snapshot before signing off. |

A viewed mark records a human action. Revalidation checks whether the patch still matches. Approval remains a human decision.

## Proposed milestones

| Priority | Goal | First useful result |
| --- | --- | --- |
| 1 | Make everyday review easy | Inspect scope and read comfortably beside an agent. |
| 2 | Make repeat reviews reliable | Return after an edit and find every file that needs another look. |
| 3 | Follow up on feedback | Check whether the next revision addresses the [exported notes](usage.md#review-feedback). |

Protect the [performance budgets](requirements.md) throughout. Prioritize progress, revalidation and responsive rendering over new integrations. The milestones describe useful increments and can overlap.

## Constraints and limitations

| Area | Design constraint or current limit |
| --- | --- |
| Repeat review | Consider bounded idle checks only if explicit verification causes delays. Preserve lazy startup and avoid periodic Git polling. |
| [Local review](architecture.md) | Use literal Git paths, disable external diff and text conversion, escape terminal controls and require explicit editor handoff. |
| Recovery | Save marks atomically, keep source text out of fingerprints and retain the last usable review on failure. |
| Rendering | Parsing and highlighting run on the UI thread. Syntax state resets per hunk. Unrelated replacements can pair by position. Long lines clip unless wrapped. |
| Refresh | Git metadata changes alone need a manual refresh. |

## Formal verification after the core features settle

Model sequences that could silently lose work or misrepresent progress. For remote drafts, check that a changed revision or missing anchor cannot silently move a comment to another side or line.

Use generated patch examples for source coordinates and terminal escaping. Keep real Git, editor handoff and watcher behavior in terminal tests. Measure resource limits with the benchmark. These checks cover behavior outside the state models.

## Distribution and maintenance

Consider prebuilt releases for Arch Linux and macOS. Record a short demo of a viewed file changing during a review and the reviewer finding it again. Extract input dispatch as interactions grow.

## Scope

Favor a small independent review tool. Defer embedded chat, bundled models, automatic approval, project management, staging and committing, a plugin system, elaborate configuration and a semantic diff engine. Reconsider them only when a concrete review problem justifies their build, runtime and maintenance costs.
