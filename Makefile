# Labyrinthography: analyse every book, compare them, then typeset the book.
BOOKS := $(wildcard books/*.yaml)
NUMBERS := $(patsubst books/%.yaml,build/%/numbers.tex,$(BOOKS))

all: book/main.pdf

build/%/numbers.tex: books/%.yaml labyrinth/*.py
	python3 -m labyrinth.build $<

build/the-trial/variants/numbers.tex: books/the-trial.yaml labyrinth/*.py
	python3 -m labyrinth.experiments $<

build/compare/numbers.tex: $(NUMBERS) labyrinth/*.py
	python3 -m labyrinth.compare $(BOOKS)

book/main.pdf: $(NUMBERS) build/the-trial/variants/numbers.tex build/compare/numbers.tex book/*.tex book/labyrinth.sty
	cd book && latexmk -lualatex -interaction=nonstopmode -halt-on-error main.tex

clean:
	rm -rf build
	cd book && latexmk -C

.PHONY: all clean zines labyrinthography-00 labyrinthography-01


# ---------------------------------------------------------------- zines
# zines/<zine>/issue-NN/ holds one issue: its figures.py, its .tex sources and the PDFs.
# Generated figures go to build/zines/<zine>/issue-NN/.
L := zines/labyrinthography
LB := build/zines/labyrinthography
export OSFONTDIR := $(CURDIR)/cache/fonts
LATEX := latexmk -lualatex -interaction=nonstopmode -halt-on-error

zines: labyrinthography-00 labyrinthography-01

# Labyrinthography, issue 00 (pilot): 48 A5 pages, imposed on A4
labyrinthography-00: $(L)/issue-00/issue-00.pdf $(L)/issue-00/issue-00-print.pdf

$(LB)/issue-00/first-steps.tex: $(L)/issue-00/figures.py books/the-trial.yaml labyrinth/*.py
	python3 $(L)/issue-00/figures.py

$(L)/issue-00/issue-00.pdf: $(L)/issue-00/issue-00.tex $(LB)/issue-00/first-steps.tex build/compare/numbers.tex build/the-trial/numbers.tex
	cd $(L)/issue-00 && $(LATEX) issue-00.tex

$(L)/issue-00/issue-00-print.pdf: $(L)/issue-00/issue-00.pdf $(L)/issue-00/issue-00-print.tex
	cd $(L)/issue-00 && $(LATEX) issue-00-print.tex

# Labyrinthography, issue 01: 32 A5 pages, imposed on four A3 sheets (duplex, flip on long edge)
labyrinthography-01: $(L)/issue-01/issue-01.pdf $(L)/issue-01/issue-01-A3.pdf

$(LB)/issue-01/first-steps.tex: $(L)/issue-01/figures.py $(LB)/issue-00/first-steps.tex labyrinth/*.py
	python3 $(L)/issue-01/figures.py letters

$(L)/issue-01/issue-01.pdf: $(L)/issue-01/issue-01.tex $(LB)/issue-01/first-steps.tex build/compare/numbers.tex build/the-trial/numbers.tex
	cd $(L)/issue-01 && $(LATEX) issue-01.tex

$(L)/issue-01/issue-01-A3.pdf: $(L)/issue-01/issue-01-A3.tex $(L)/issue-01/issue-01.pdf
	cd $(L)/issue-01 && lualatex -interaction=nonstopmode issue-01-A3.tex && lualatex -interaction=nonstopmode issue-01-A3.tex
