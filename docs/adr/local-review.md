# Local review pipeline

Use Git to list changes and generate one patch at a time. This keeps Git semantics and avoids linking a second Git implementation. The cost is synchronous subprocess latency when changing files.

Project each hunk into rows carrying old and new source coordinates. Keep the terminal and editor separate from patch parsing. Editor handoff releases the terminal and restores the review by path and source line. Highlighting consumes sanitized source and has a fixed budget per patch.

Keep this implementation while it meets the [requirements](../requirements.md). If a different language becomes worthwhile, carry the terminal workloads and behavioral checks across. Compare the same interactions before replacing working code.
