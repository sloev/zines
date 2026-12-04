# Every zine lives in zines/<zine>/: code/ makes it, issues/<issue>/ holds the finished PDFs.
# Nothing zine-specific lives outside its folder; this Makefile only hands over to each
# zine's own code/Makefile.
#
#   make                    every issue of every zine
#   make labyrinthography   one zine
ZINES := $(patsubst zines/%/code,%,$(wildcard zines/*/code))

all: $(ZINES)

$(ZINES):
	$(MAKE) -C zines/$@/code

.PHONY: all $(ZINES)
