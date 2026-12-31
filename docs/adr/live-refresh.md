# Keep the displayed patch stable during edits

Watch mode uses Blood's recursive inotify backend on Linux and FSEvents on macOS. Attach before loading so changes during startup can trigger another refresh. Check the coalesced event queue every 150 ms while waiting for input. Only rerun Git on events, overflow or explicit refresh. An ordinary review has no watcher or periodic timer.

Build the replacement review separately. Keep the selected path and closest working-tree line when available. Keep the last snapshot on Git failure. Empty comparisons remain navigable in watch mode so a new change can restart review.

For watch events with an open patch, build the inventory separately and compare the incoming patch fingerprint without projecting new rows. Keep the existing source rows, tokens, viewport, context and patch identity until an explicit transition. Track the displayed mark separately when the tree has a newer version. A missing path occupies a temporary final slot until another patch opens or the user refreshes.

For historical comparisons, retain the requested revision expression separately from the commit IDs used for Git reads. Resolve the names on a candidate review before listing its files. Publish that review only after loading it successfully. PR and stack endpoints remain fixed for the session.
