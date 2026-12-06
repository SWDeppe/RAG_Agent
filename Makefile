NAME := rag-against-the-machine
UV ?= uv

HF_HOME := /goinfre/$$USER/.SWDeppeRagAgent/HF/
TMPDIR := /goinfre/$(USER)/.SWDeppeRagAgent/tmp

.PHONY: $(NAME) install run debug clean lint lint-strict

$(NAME): install

install:
	mkdir -p $(HF_HOME) $(TMPDIR)
	$(UV) sync

run:
	$(UV) run python -m src

debug:
	$(UV) run python -m pdb -m src

clean:
	find . -type d \( -name __pycache__ -o -name .mypy_cache -o -name .pytest_cache \) -prune -exec rm -rf {} +
	find . -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete

lint:
	$(UV) run flake8 src/
	$(UV) run mypy src/ --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(UV) run flake8 src/
	$(UV) run mypy src/ --strict
