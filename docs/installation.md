# Installation and development

Revy ships as source. It targets macOS and Arch Linux. You need Git and a UTF-8 terminal to use it. To build from source, install [Blood](https://github.com/anomalyco/blood#get-started) and [just](https://just.systems/). The compiler version is pinned in [package.blood](../package.blood).

## Build and try it

Clone the repository if you don’t already have a checkout.

```sh
git clone https://github.com/gbo-dev/revy.git
cd revy
```

From the checkout root, install the pinned toolchain if needed, fetch the packages in [package.lock](../package.lock) and build the executable. The first fetch requires network access.

```sh
blood toolchain install 0.0.25
blood pkg fetch
just build
./revy --version
./revy --help
./revy show
```

`./revy show` opens the latest commit, even in a clean checkout. Press `q` to exit. To try your own changes without installing, run `just run /path/to/repository`. The target repository needs at least one commit.

If the compiler reports a missing package provenance receipt, run `blood pkg fetch` from the checkout and retry. Repeat the fetch when the lockfile changes.

Recipes use `~/.blood/bin/blood`. If Blood is installed elsewhere, set `export BLOOD="$(command -v blood)"`. You can also build without just using `blood build --release -o revy`.

## Install or remove

```sh
just install
export PATH="$HOME/.local/bin:$PATH"
revy --help
```

Installation replaces `~/.local/bin/revy`. Add the PATH line to your shell profile if needed. To uninstall, remove that executable. Your [settings](configuration.md) and [review history](usage.md#viewed-files) remain on disk.

## Development

Run `just` to list recipes. Lint, terminal tests and benchmarks need Python 3.9 or later and use only its standard library. They create temporary Git repositories and use a local remote for pull request tests.

| Command | What it checks |
| --- | --- |
| `just lint` | Blood warnings, dead code and [branching limits](../CONTRIBUTING.md#code-quality) |
| `just check` | Compiler checks, Blood tests and lint |
| `just integration` | CLI and terminal tests against the release build |
| `just perf` | Release build against the [performance budgets](requirements.md) |
| `just verify` | All of the above plus repeat-review checks |

GitHub Actions runs `just check integration repeat-perf` on Ubuntu and macOS on pushes to `main` unless only root Markdown files or files under `docs/` changed. You can also start it manually. Each runner caches Blood and its packages by platform, manifest and lockfile. Two workers run the integration scripts against one release build. Run `just verify` locally on an idle machine to enforce timing and resource budgets. CI builds the executable for testing and publishes no binaries.

## Profiling

Run `just profile` or `python3 tests/perf.py --profile` after building. Each row measures a separate process from startup to exit, including any Git children accounted for by the OS. Compare rows with the launch baseline. The profile uses a Go patch and reports medians. Use `just verify` for the acceptance gates.

On macOS the Revy and children columns sample CPU just before quit. Children include Git and toolchain discovery. The total includes shutdown. Each column reports its own median, so the two samples may not add up to the total.

When PATH selects Apple's system Git launcher, Revy looks for Git under the active macOS developer tools link (`/var/db/xcode_select_link`). If that executable is unavailable or `DEVELOPER_DIR` is set, Revy asks `/usr/bin/xcrun --find git` and falls back to Git on PATH if discovery fails. Custom installations and wrappers take precedence as usual. To measure the remaining cost of discovery, compare with the developer toolchain already on PATH in a temporary environment.

```sh
just profile
PATH="$(dirname "$(xcrun -f git)"):$PATH" just profile
```

## Compiler upgrades

The project pins the compiler in package.blood and locks dependencies in package.lock. Run `just updates` for an on-demand update check. Run `(cd ~ && ~/.blood/bin/blood update)` to update the user default, then `just pin X.Y.Z` here to adopt and test that version. Keep both files together. If a release breaks the build, restore both files from the last working snapshot.
