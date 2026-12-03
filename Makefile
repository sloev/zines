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

zine: zine/zine.pdf zine/zine-print.pdf

build/zine/first-steps.tex: zine/figures.py books/the-trial.yaml labyrinth/*.py
	python3 zine/figures.py

zine/zine.pdf: zine/zine.tex build/zine/first-steps.tex build/compare/numbers.tex build/the-trial/numbers.tex
	cd zine && latexmk -lualatex -interaction=nonstopmode -halt-on-error zine.tex

zine/zine-print.pdf: zine/zine.pdf zine/zine-print.tex
	cd zine && latexmk -lualatex -interaction=nonstopmode -halt-on-error zine-print.tex

clean:
	rm -rf build
	cd book && latexmk -C

.PHONY: all clean zine zine16

# 16-page A5 booklet, imposed on two A3 sheets (duplex, flip on long edge)
zine16: zine16/zine16.pdf zine16/zine16-A3.pdf

build/zine16/trial-right.pdf: zine16/figures16.py labyrinth/*.py
	python3 zine16/figures16.py

zine16/zine16.pdf: zine16/zine16.tex build/zine16/trial-right.pdf build/compare/numbers.tex build/the-trial/numbers.tex
	cd zine16 && latexmk -lualatex -interaction=nonstopmode -halt-on-error zine16.tex

zine16/zine16-A3.pdf: zine16/zine16-A3.tex zine16/zine16.pdf
	cd zine16 && lualatex -interaction=nonstopmode zine16-A3.tex && lualatex -interaction=nonstopmode zine16-A3.tex
