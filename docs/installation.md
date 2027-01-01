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

| Build issue | Action |
| --- | --- |
| Missing package provenance receipt or changed lockfile | Run `blood pkg fetch` from the checkout. |
| Blood installed outside `~/.blood/bin` | Run `export BLOOD="$(command -v blood)"`. |
| Building without just | Run `blood build --release -o revy`. |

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

GitHub Actions runs `just check integration repeat-perf` on Ubuntu and macOS for pushes to `main`, skipping docs-only changes under `docs/` or in root Markdown files. Manual runs are available. CI publishes no binaries. Run `just verify` locally on an idle machine for timing and resource limits.

## Profiling

Run `just profile` or `python3 tests/perf.py --profile` after building. Each row measures a separate process from startup to exit, including any Git children accounted for by the OS. Compare rows with the launch baseline. The profile uses a Go patch and reports medians. Use `just verify` for the acceptance gates.

On macOS the Revy and children columns sample CPU just before quit. Children include Git and toolchain discovery. The total includes shutdown. Each column reports its own median, so the two samples may not add up to the total.

On macOS, custom Git installations and wrappers take precedence. For Apple’s system launcher, Revy checks the active developer tools link, tries `xcrun --find git` if needed or if `DEVELOPER_DIR` is set, then falls back to PATH. Compare discovery costs with the toolchain already on PATH.

```sh
just profile
PATH="$(dirname "$(xcrun -f git)"):$PATH" just profile
```

## Compiler upgrades

| Task | Command |
| --- | --- |
| Check for updates | `just updates` |
| Update your default compiler | `(cd ~ && ~/.blood/bin/blood update)` |
| Adopt and test a release in this checkout | `just pin X.Y.Z` |

Keep [package.blood](../package.blood) and [package.lock](../package.lock) together. If a release breaks the build, restore both from the last working snapshot.
