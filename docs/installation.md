# Installation and development

Target Arch Linux and macOS with Git, [Blood](https://github.com/anomalyco/blood) and [just](https://just.systems/). The recipes look for Blood at `~/.blood/bin/blood`. Override with `BLOOD`. Tests that drive a pseudo-terminal require Python 3.

```sh
just build
just run /path/to/repository
just verify
just install
```

Installation writes `~/.local/bin/revy`, replacing any previous installation there. Add that directory to PATH. For a local release, run verification and distribute the resulting host-specific `revy` executable. The viewer requires Git at runtime.

With Blood on PATH the equivalent commands are

```sh
blood check
blood test
blood lint
blood build --release -o revy
python3 perf.py
python3 -B editor_test.py
python3 -B viewed_test.py
python3 -B refresh_test.py
python3 -B cancel_test.py
mkdir -p ~/.local/bin
install -m 755 revy ~/.local/bin/revy
```

## Profiling

Run `just profile` or `python3 perf.py --profile` after building. Each row measures a separate process from startup to exit, including any Git children accounted for by the OS. Compare rows with the launch baseline. The profile uses a Go patch and reports medians. Use `just verify` for the acceptance gates.

On macOS the Revy and children columns sample CPU just before quit. Children include Git and toolchain discovery. The total includes shutdown. Each column reports its own median, so the two samples may not add up to the total.

When PATH selects Apple's system Git launcher, Revy asks `/usr/bin/xcrun --find git` for the active toolchain once per terminal session. A failed lookup falls back to Git on PATH. Custom installations and wrappers take precedence as usual. To measure the remaining cost of discovery, compare with the developer toolchain already on PATH in a temporary environment.

```sh
just profile
PATH="$(dirname "$(xcrun -f git)"):$PATH" just profile
```

## Compiler upgrades

The project pins the compiler in package.blood and locks dependencies in package.lock. Run `just updates` for an on-demand update check. Run `(cd ~ && ~/.blood/bin/blood update)` to update the user default, then `just pin X.Y.Z` here to adopt and test that version. Keep both files together. If a release breaks the build, restore both files from the last working snapshot.
