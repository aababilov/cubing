PYTHON      ?= python3
RENDER      := tools/render_sheet.py
CUBEGEN     ?= cubegen
OUT_PATTERN ?= {lang}/pdf/{slug}.pdf

GUIDES      := pyraminx-beginners pyraminx-l3e 2x2-beginners 3x3-beginners 3x3-2look-oll-pll 3x3-patterns

.PHONY: all $(GUIDES)

all: $(GUIDES)

$(GUIDES):
	$(PYTHON) $(RENDER) sheets/$@.yaml --cubegen $(CUBEGEN) --out-pattern "$(OUT_PATTERN)" --strict
