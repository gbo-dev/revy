# Revy

Review local Git changes side by side in your terminal. Mark files as viewed and spot later edits without rereading every patch. Jump to your editor and return to the refreshed diff.

[Performance targets](docs/requirements.md) include a 50 ms median first frame and 4 ms p99 scrolling on the benchmark workload.

| Task | Keys |
| --- | --- |
| Move between files | Ctrl+h / Ctrl+l |
| Move between hunks | K / J |
| Find text across patches | / then n / N |
| Fuzzy find a changed file | f or Ctrl+p |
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
