blood := env_var_or_default("BLOOD", home_directory() + "/.blood/bin/blood")

# Show development commands.
default:
    @just --list

# Build the native viewer.
build:
    "{{blood}}" build --release -o revy

# Review changes in the given Git working directory.
run repo=invocation_directory(): build
    cd "{{repo}}" && "{{justfile_directory()}}/revy"

# Check the package, tests and lints.
check:
    "{{blood}}" check
    "{{blood}}" test
    just lint

# Reject unused definitions and growth in highly branched functions.
lint:
    "{{blood}}" lint --dead
    "{{blood}}" map --hotspots --limit 1000 --json revy | python3 -B tests/complexity.py

# Check for stable Blood releases without changing the toolchain.
updates:
    cd "$HOME" && "{{blood}}" update --check

# Adopt an installed compiler version and verify its library snapshot.
pin version:
    "{{blood}}" toolchain use "{{version}}"
    "{{blood}}" pkg lock
    just check
    just build

# Enforce the local review performance budgets with a real pseudo-terminal.
perf: build
    GIT_CONFIG_GLOBAL=/dev/null python3 -B tests/perf.py

# Measure repeat review CPU and memory and verify counts after each edit.
repeat-perf: build
    GIT_CONFIG_GLOBAL=/dev/null python3 -B tests/repeat_perf.py

# Run correctness checks and enforce the performance requirements.
verify: check perf repeat-perf integration

# Exercise the release binary without machine-specific performance gates.
integration: build
    printf '%s\n' tests/*_test.py | GIT_CONFIG_GLOBAL=/dev/null xargs -n 1 -P 2 python3 -B

# Check command-line output outside a Git repository.
cli-test: build
    python3 -B tests/cli_test.py

# Check terminal handoff, line targeting, refresh and editor failure.
editor-test: build
    GIT_CONFIG_GLOBAL=/dev/null python3 -B tests/editor_test.py

# Install the release binary in the user’s local bin directory.
install: build
    mkdir -p "$HOME/.local/bin"
    install -m 755 revy "$HOME/.local/bin/revy"

# Check viewed state, XDG fallback and change detection in a disposable repository.
viewed-test: build
    GIT_CONFIG_GLOBAL=/dev/null python3 -B tests/viewed_test.py
    GIT_CONFIG_GLOBAL=/dev/null python3 -B tests/revalidate_test.py

# Exercise Git revisions, manual refresh and native filesystem notifications.
refresh-test: build
    GIT_CONFIG_GLOBAL=/dev/null python3 -B tests/refresh_test.py

# Profile launch, navigation and file switching separately on a Go fixture.
profile: build
    GIT_CONFIG_GLOBAL=/dev/null python3 -B tests/perf.py --profile

# Interrupt stalled Git groups and verify the previous patch remains usable.
cancel-test: build
    GIT_CONFIG_GLOBAL=/dev/null python3 -B tests/cancel_test.py

# Check note coordinates, local feedback export and stale-patch handling.
feedback-test: build
    GIT_CONFIG_GLOBAL=/dev/null python3 -B tests/feedback_test.py
