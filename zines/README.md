# Zines

One folder per zine, one folder per issue inside it:

```
zines/
  <zine>/
    README.md          what the zine is, and a list of its issues
    issue-NN/
      figures.py       makes this issue's figures into build/zines/<zine>/issue-NN/
      issue-NN.tex     the pages in reading order (A5)
      issue-NN-*.tex   the print imposition
      issue-NN*.pdf    the finished PDFs, committed
```

Every issue is built from the repository root with `make <zine>-NN` (see the Makefile);
`make zines` builds them all. Sources reach shared things with paths relative to the issue
folder (`../../../build/` for numbers and figures). Fonts are found by name: the Makefile sets
`OSFONTDIR` to `cache/fonts`; to run `lualatex` by hand, set it yourself
(`export OSFONTDIR=$PWD/cache/fonts` from the repository root).

To start a new issue, copy the latest issue folder to the next number, rename its files,
point `figures.py` at `build/zines/<zine>/issue-NN`, and add a target to the Makefile.
To start a new zine, add a folder next to the existing ones with its own README.

Published at <https://supernihil.party/zines>.

| zine | issues |
|---|---|
| [labyrinthography](labyrinthography/) | [00 (pilot)](labyrinthography/issue-00/), [01](labyrinthography/issue-01/) |
