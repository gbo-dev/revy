# Revy

Review local Git changes side by side in your terminal. Jump between hunks, open a line in your editor and return to the refreshed diff.

| Task | Keys |
| --- | --- |
| Move between files | Ctrl+h / Ctrl+l |
| Move between hunks | K / J |
| Toggle viewed status | v |
| Edit the selected line | e |
| Show keys or quit | ? / q |

Designed for Arch Linux and macOS. Build with Blood and just. Point the viewer at a Git working tree with a HEAD commit.

```sh
just run /path/to/repository
# After installation, inside a working tree
revy --watch
revy show @~1
revy main...@
```

[Installation](docs/installation.md) · [Usage](docs/usage.md) · [Editor configuration](docs/configuration.md) · [Project documentation](docs/README.md)
