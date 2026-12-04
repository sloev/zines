# zines

Zines by supernihil, with the code that makes them. Published at
<https://supernihil.party/zines>.

<a href="https://www.buymeacoffee.com/sloev" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/default-pink.png" alt="Buy Me A Coffee" height="51px" width="217px"></a>

## Zines

| zine | what it is | issues |
|---|---|---|
| [labyrinthography](zines/labyrinthography/) | Novels drawn as the walk their sentences make | [00 (pilot)](zines/labyrinthography/issues/issue-00/), [01](zines/labyrinthography/issues/issue-01/) |

## Layout

Everything that belongs to one zine lives in its own folder, and nothing outside it:

```
zines/<zine>/
  README.md            what the zine is, its issues, how to print them
  code/                everything that makes it: LaTeX, Markdown, scripts, data, its own Makefile
  issues/<issue>/      the rendered PDFs of one issue, and a README with how to print it
```

The root holds only what all zines share: this README, the [`Makefile`](Makefile) (it just
runs each zine's own `code/Makefile`), the licence, and [`docs/`](docs/), a GitHub Pages
site that forwards to supernihil.party/zines.

```
make                    # every issue of every zine
make labyrinthography   # one zine
```

To start a new zine, make `zines/<name>/` with a `README.md`, a `code/` folder with a
`Makefile` whose default target renders every issue into `../issues/<issue>/`, and an
`issues/` folder. The root Makefile finds it by itself.
