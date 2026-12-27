# Project instructions

- Keep the review loop simple and keyboard-driven. Prefer Blood's standard library and existing packages. Weigh build cost, runtime overhead and maintenance before adding dependencies.
- Use the pinned compiler. Keep package.blood and package.lock together. Consult `blood guide` and `blood show` for the installed APIs.
- Prototype first. Test visible behavior, source coordinates, error recovery and resource limits. Run `just verify` after changes. Keep the [performance budgets](docs/requirements.md) intact.
- Use commented just recipes. Keep the README short and put durable decisions and workflows in [docs](docs/README.md).
- Follow the scoped-commits skill. Use focused commits with a short imperative subject such as `view: clarify diff edges`. Keep history linear.
