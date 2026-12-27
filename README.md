# Revy


[Performance targets](docs/requirements.md) include a 50 ms median first frame and 4 ms p99 scrolling on the benchmark workload.

| Task | Keys |
| --- | --- |
| Next / previous file | Ctrl+j / Ctrl+k |
| Full file / expand locally / collapse | a / Enter / Esc |
| Move between hunks | K / J |
| Find text across patches | / then n / N |
| Fuzzy find a changed file | f or Ctrl+p |
| Toggle viewed status | v |
| Open in editor | e |
| Show keys or quit | ? / q |

Designed for Arch Linux and macOS. Build with Blood and just. Point the viewer at a Git working tree with a HEAD commit.

```sh
just run /path/to/repository
# After installation, inside a working tree
revy --watch
revy --borders
revy show @~1
revy main...@
```

[Installation](docs/installation.md) · [Usage](docs/usage.md) · [Configuration](docs/configuration.md) · [Project documentation](docs/README.md)
