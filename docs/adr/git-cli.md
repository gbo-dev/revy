# Use the Git CLI for repository access

Use Git to list changes and generate the patch for the active file. This keeps Git semantics and avoids linking a second Git implementation. Each Git read owns a process group so cancellation stops helpers too. Check for input while reading stdout and waiting for exit. Send unused stderr directly to the null device so a noisy helper cannot block on diagnostics or grow a capture buffer. Git exit status determines success. Publish a patch only after a successful read so cancellation cannot pair a new filename with the previous diff.

Git owns object storage, revision resolution, worktree discovery and diff generation. Use machine-readable CLI output and literal paths. Avoid reading Git's private files.

Keep credentials and TLS outside the viewer. Use authenticated provider clients for future remote adapters. Revisit this boundary before introducing any direct networking. Blood's [security policy](https://github.com/anomalyco/blood/blob/dev/.github/SECURITY.md) documents the current limitations.
