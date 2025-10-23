PYTHON ?= python3
REPO_ROOT := $(abspath .)

.PHONY: toc

toc:
	$(PYTHON) scripts/list_notebooks.py $(REPO_ROOT)
