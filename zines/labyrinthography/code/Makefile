# Labyrinthography: everything that makes the zine. Run make from this folder (code/).
#
#   make              every issue, rendered into ../issues/issue-NN/
#   make engine       analyse every issue's books and compare them (into build/)
#   make issue-02     one issue
#   make essay-book   the long essay on the engine (essay-book/essay-book.pdf; not an issue)
#
# The engine writes into build/ and downloads texts and fonts into cache/ (both gitignored).
# LaTeX runs here in code/; finished issue PDFs are copied to ../issues/issue-NN/.
# each issue compares its own five books
BOOKS01 := books/the-trial.yaml books/bartleby.yaml books/yellow-wallpaper.yaml books/heart-of-darkness.yaml books/pride-and-prejudice.yaml
BOOKS02 := books/frankenstein.yaml books/jekyll-and-hyde.yaml books/dorian-gray.yaml books/dracula.yaml books/turn-of-the-screw.yaml
num = $(patsubst books/%.yaml,build/%/numbers.tex,$(1))
ENGINE := $(call num,$(BOOKS01)) build/the-trial/variants/numbers.tex build/compare/numbers.tex
ENGINE02 := $(call num,$(BOOKS02)) build/compare-02/numbers.tex
OUT := ../issues
export OSFONTDIR := $(CURDIR)/cache/fonts
LATEX := latexmk -lualatex -interaction=nonstopmode -halt-on-error

all: issue-01 issue-02

engine: $(ENGINE) $(ENGINE02)

build/%/numbers.tex: books/%.yaml labyrinth/*.py
	python3 -m labyrinth.build $<

build/the-trial/variants/numbers.tex: books/the-trial.yaml labyrinth/*.py
	python3 -m labyrinth.experiments $<

build/compare/numbers.tex: $(call num,$(BOOKS01)) labyrinth/*.py
	python3 -m labyrinth.compare $(BOOKS01)

build/compare-02/numbers.tex: $(call num,$(BOOKS02)) labyrinth/*.py
	python3 -m labyrinth.compare --out compare-02 $(BOOKS02)

# ---------------------------------------------------------------- issue 01
# 32 A5 pages; print file: 4 A3 sheets (duplex, flip on long edge), pamphlet stitch
issue-01: $(OUT)/issue-01/issue-01.pdf $(OUT)/issue-01/issue-01-A3.pdf

build/issue-01/first-steps.tex: figures-01.py $(ENGINE)
	python3 figures-01.py letters

issue-01.pdf: issue-01.tex build/issue-01/first-steps.tex $(ENGINE)
	$(LATEX) issue-01.tex

issue-01-A3.pdf: issue-01-A3.tex issue-01.pdf
	lualatex -interaction=nonstopmode issue-01-A3.tex && lualatex -interaction=nonstopmode issue-01-A3.tex

# ---------------------------------------------------------------- issue 02
# five new books; figures-02.py lets the analysis choose the layout (featured book, order, leads)
issue-02: $(OUT)/issue-02/issue-02.pdf $(OUT)/issue-02/issue-02-A3.pdf

build/issue-02/layout.tex: figures-02.py $(ENGINE02)
	python3 figures-02.py letters

issue-02.pdf: issue-02.tex build/issue-02/layout.tex $(ENGINE02)
	$(LATEX) issue-02.tex

issue-02-A3.pdf: issue-02-A3.tex issue-02.pdf
	lualatex -interaction=nonstopmode issue-02-A3.tex && lualatex -interaction=nonstopmode issue-02-A3.tex

# ---------------------------------------------------------------- publish an issue PDF
$(OUT)/issue-01/%.pdf: %.pdf
	mkdir -p $(dir $@) && cp $< $@

$(OUT)/issue-02/%.pdf: %.pdf
	mkdir -p $(dir $@) && cp $< $@

# ---------------------------------------------------------------- the essay book (not an issue)
essay-book: essay-book/essay-book.pdf

essay-book/essay-book.pdf: essay-book/*.tex essay-book/labyrinth.sty $(ENGINE)
	cd essay-book && $(LATEX) essay-book.tex

clean:
	rm -rf build
	rm -f *.aux *.log *.fls *.fdb_latexmk *.out issue-*.pdf
	cd essay-book && latexmk -c essay-book.tex

.PHONY: all engine clean issue-01 issue-02 essay-book
