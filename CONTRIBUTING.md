# Contributing to Revy

Revy focuses on fast, keyboard-driven Git review. For a feature idea, describe the review task and the smallest interaction that would help. Check the [plan](docs/plan.md) for related proposals.

## Reporting problems

For suspected vulnerabilities, follow the [security policy](SECURITY.md) before sharing details.

Include the output of `revy --version`, the Revy commit, operating system, terminal, terminal size, Git version and the shortest sequence of commands and keys that reproduces the problem. Describe what you expected and what appeared. Use a disposable repository or a redacted example. Screenshots and terminal logs can expose source code, local paths and review notes.

## Working on the code

Follow the [build instructions](docs/installation.md). Run `just check` during development and `just verify` on an idle machine before submitting changes. For performance issues, include the failing workload and the [benchmark results](docs/requirements.md).

- Start at [main.blood](src/main.blood) for input handling and [cli.blood](src/cli.blood) for command-line options.
- [git.blood](src/git.blood) reads Git output. [review.blood](src/review.blood) projects patches into source rows. [view.blood](src/view.blood) draws the terminal.
- [viewed.blood](src/viewed.blood) stores progress. [revalidate.blood](src/revalidate.blood) checks saved marks and [final_check.blood](src/final_check.blood) checks the entire review.
- Keep Blood tests near the implementation. Use the [terminal tests](tests/) for interactions that depend on Git, terminal output or filesystem events.

## Code quality

Run `just lint` for quick feedback. Blood checks warnings and unused definitions. Helpers used only by tests are allowed. The complexity check uses Blood’s count of independent paths through a function. The limit is 40. Eight existing functions above that limit have individual ceilings in [the check](tests/complexity.py). Lower or remove a ceiling when simplifying one of them.

When a change exceeds a limit, look for a decision you can name and test separately. For example, keep key handling separate from the rules that decide which hunk to select.

Prefer existing packages. Keep [package.blood](package.blood) and [package.lock](package.lock) in sync. Cover visible behavior, source coordinates, error recovery and resource limits where relevant. Update the [documentation](docs/README.md) when behavior changes and remove shipped proposals from the plan.

Keep commits focused and use short, scoped subjects such as `view: preserve line numbers when wrapping`. Include how you tested the change and a before-and-after example for visible changes.
