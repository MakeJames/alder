PROJECT_VERSION := $(shell uv version --short)

BUILD_DIR := build/deploy
DIST_DIR := dist

UV ?= $(shell command -v uv 2>/dev/null

.PHONY:
	build
	check
	check-uv
	clean
	test
	version

build:
	mkdir -p $(DIST_DIR)
	uv build --wheel --clear --out-dir $(DIST_DIR)

check-uv:
	@if [ -z "$(UV)" ] || [ ! -x "$(UV)" ]; then \
		echo "uv could not be found."; \
		echo "Set UV=/path/to/uv or add uv to PATH."; \
		exit 1; \
	fi

check: check-uv
	$(UV) run ruff format --check .
	$(UV) run ruff check .
	$(UV) run mypy src/
	$(UV) run pytest

clean: check-uv
	rm -rf $(BUILD_DIR) $(DIST_DIR)
	$(UV) run pyclean

test: check-uv
	$(UV) run pytest

version: check-uv
	$(UV) version --short
