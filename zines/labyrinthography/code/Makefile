# Labyrinthography: everything that makes the zine. Run make from this folder (code/).
#
#   make              every issue, rendered into ../issues/issue-NN/
#   make engine       analyse the five books and compare them (into build/)
#   make issue-01     one issue
#   make essay-book   the long essay on the engine (essay-book/essay-book.pdf; not an issue)
#
# The engine writes into build/ and downloads texts and fonts into cache/ (both gitignored).
# LaTeX runs here in code/; finished issue PDFs are copied to ../issues/issue-NN/.
BOOKS := $(wildcard books/*.yaml)
NUMBERS := $(patsubst books/%.yaml,build/%/numbers.tex,$(BOOKS))
ENGINE := $(NUMBERS) build/the-trial/variants/numbers.tex build/compare/numbers.tex
OUT := ../issues
export OSFONTDIR := $(CURDIR)/cache/fonts
LATEX := latexmk -lualatex -interaction=nonstopmode -halt-on-error

all: issue-00 issue-01

engine: $(ENGINE)

build/%/numbers.tex: books/%.yaml labyrinth/*.py
	python3 -m labyrinth.build $<

build/the-trial/variants/numbers.tex: books/the-trial.yaml labyrinth/*.py
	python3 -m labyrinth.experiments $<

build/compare/numbers.tex: $(NUMBERS) labyrinth/*.py
	python3 -m labyrinth.compare $(BOOKS)

# ---------------------------------------------------------------- issue 00 (pilot)
# 48 A5 pages; print file: 12 A4 sheets, saddle stitch
issue-00: $(OUT)/issue-00/issue-00.pdf $(OUT)/issue-00/issue-00-print.pdf

build/issue-00/first-steps.tex: figures-00.py $(ENGINE)
	python3 figures-00.py

issue-00.pdf: issue-00.tex build/issue-00/first-steps.tex $(ENGINE)
	$(LATEX) issue-00.tex

issue-00-print.pdf: issue-00-print.tex issue-00.pdf
	$(LATEX) issue-00-print.tex

# ---------------------------------------------------------------- issue 01
# 32 A5 pages; print file: 4 A3 sheets (duplex, flip on long edge), pamphlet stitch
issue-01: $(OUT)/issue-01/issue-01.pdf $(OUT)/issue-01/issue-01-A3.pdf

build/issue-01/first-steps.tex: figures-01.py build/issue-00/first-steps.tex $(ENGINE)
	python3 figures-01.py letters

issue-01.pdf: issue-01.tex build/issue-01/first-steps.tex $(ENGINE)
	$(LATEX) issue-01.tex

issue-01-A3.pdf: issue-01-A3.tex issue-01.pdf
	lualatex -interaction=nonstopmode issue-01-A3.tex && lualatex -interaction=nonstopmode issue-01-A3.tex

# ---------------------------------------------------------------- publish an issue PDF
$(OUT)/issue-00/%.pdf: %.pdf
	mkdir -p $(dir $@) && cp $< $@
$(OUT)/issue-01/%.pdf: %.pdf
	mkdir -p $(dir $@) && cp $< $@

# ---------------------------------------------------------------- the essay book (not an issue)
essay-book: essay-book/essay-book.pdf

essay-book/essay-book.pdf: essay-book/*.tex essay-book/labyrinth.sty $(ENGINE)
	cd essay-book && $(LATEX) essay-book.tex

clean:
	rm -rf build
	rm -f *.aux *.log *.fls *.fdb_latexmk *.out issue-*.pdf
	cd essay-book && latexmk -c essay-book.tex

.PHONY: all engine clean issue-00 issue-01 essay-book
