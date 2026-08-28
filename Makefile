.PHONY: install run clean
ARGS ?= --help
install:
	uv sync
run:
	uv run python -m src $(ARGS)
clean:
	rm -rf __pycache__
