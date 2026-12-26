blood := env("BLOOD", home_directory() + "/.blood/bin/blood")

# Show development commands.
default:
    @just --list

# Build the native viewer.
build:
    {{blood}} build --release -o lumen

# Review changes in the given Git working directory.
run repo=invocation_directory(): build
    cd "{{repo}}" && "{{justfile_directory()}}/lumen"

# Check the package, tests and lints.
check:
    {{blood}} check
    {{blood}} test
    {{blood}} lint

# Check for stable Blood releases without changing the toolchain.
updates:
    cd "$HOME" && {{blood}} update --check

# Adopt an installed compiler version and verify its library snapshot.
pin version:
    {{blood}} toolchain use "{{version}}"
    {{blood}} pkg lock
    just check
    just build

# Enforce the local review performance budgets with a real pseudo-terminal.
perf: build
    python3 perf.py

# Run correctness checks and enforce the performance requirements.
verify: check perf editor-test

# Check terminal handoff, line targeting, refresh and editor failure.
editor-test: build
    python3 -B editor_test.py

# Install the release binary under a separate name from the Rust viewer.
install: build
    mkdir -p "$HOME/.local/bin"
    install -m 755 lumen "$HOME/.local/bin/lumen-blood"
