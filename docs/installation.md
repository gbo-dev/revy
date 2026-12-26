# Installation and development

Use macOS or Linux with Git, [Blood](https://github.com/anomalyco/blood) and [just](https://just.systems/). The recipes look for Blood at `~/.blood/bin/blood`. Override with `BLOOD`. Tests that drive a pseudo-terminal require Python 3.

```sh
just build
just run /path/to/repository
just verify
just install
```

Installation writes `~/.local/bin/lumen-blood`, replacing any previous installation there. Add that directory to PATH. For a local release, run verification and distribute the resulting host-specific `lumen` executable as `lumen-blood`. The viewer requires Git at runtime.

With Blood on PATH the equivalent commands are

```sh
blood check
blood test
blood lint
blood build --release -o lumen
python3 perf.py
python3 -B editor_test.py
mkdir -p ~/.local/bin
install -m 755 lumen ~/.local/bin/lumen-blood
```

## Compiler upgrades

The project pins the compiler in package.blood and locks dependencies in package.lock. Run `just updates` for an on-demand update check. Run `(cd ~ && ~/.blood/bin/blood update)` to update the user default, then `just pin X.Y.Z` here to adopt and test that version. Keep both files together. If a release breaks the build, restore both files from the last working snapshot.
