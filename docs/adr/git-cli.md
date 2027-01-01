# Use the Git CLI for repository access

Use Git’s machine-readable output and literal paths for discovery, revision resolution and patch generation. This preserves Git semantics without linking another implementation or reading private repository files.

| Risk | Handling |
| --- | --- |
| Slow Git read | Check input while reading stdout and waiting for exit. Give each read a process group so cancellation stops helpers too. |
| Noisy helper | Send unused stderr to the null device to avoid blocking or unbounded buffering. |
| Cancelled or failed read | Publish the filename and patch together only after Git exits successfully. |

Keep credentials and TLS outside the viewer. Use authenticated provider clients for future remote adapters. Revisit this boundary before introducing any direct networking. Blood's [security policy](https://github.com/anomalyco/blood/blob/dev/.github/SECURITY.md) documents the current limitations.
