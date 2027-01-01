# Keep the displayed patch stable during edits

Watch mode uses Blood's recursive inotify backend on Linux and FSEvents on macOS. Attach before loading so changes during startup can trigger another refresh. Check the coalesced event queue every 150 ms while waiting for input. Only rerun Git on events, overflow or explicit refresh. An ordinary review has no watcher or periodic timer.

| Event | What changes |
| --- | --- |
| Watch event | Build a new inventory and compare fingerprints without projecting rows. Track the displayed mark separately. Keep rows, tokens, viewport, context and patch identity intact. |
| Open path disappears | Keep a temporary final entry until refresh or another patch opens. |
| Explicit refresh | Build a replacement separately. Retain the selected path and closest working-tree line when available. Keep the last snapshot on Git failure. |
| Empty watch comparison | Stay interactive so a new edit can restart review. |
| Historical refresh | Resolve the original revision expression on a candidate review. Publish only after loading succeeds. PR and stack endpoints stay fixed for the session. |
