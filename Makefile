PYTHON      ?= python3
RENDER      := tools/render_sheet.py
CUBEGEN     ?= cubegen
OUT_PATTERN ?= {lang}/pdf/{slug}.pdf

GUIDES      := pyraminx-beginners pyraminx-l3e 2x2-beginners 2x2-ortega 3x3-beginners 3x3-2look-oll-pll 3x3-intuitive-f2l 3x3-patterns fto-beginners

.PHONY: all $(GUIDES) fto-guide-img site-icons

all: $(GUIDES)

$(GUIDES):
	$(PYTHON) $(RENDER) sheets/$@.yaml --cubegen $(CUBEGEN) --out-pattern "$(OUT_PATTERN)" --strict

fto-guide-img:
	$(CUBEGEN) -config en/guides/fto-beginners/diagrams.yaml

site-icons:
	$(CUBEGEN) -config assets/icons/icons.yaml
