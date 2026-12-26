PROJECT_VERSION := $(shell uv version --short)

BUILD_DIR := build/deploy
DIST_DIR := dist

UV ?= $(shell command -v uv 2>/dev/null)
NPX ?= $(shell command -v npx 2>/dev/null)

.PHONY:
	build
	check
	check-uv
	check-npx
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

check-npx:
	@if [ -z "$(NPX)" ] || [ ! -x "$(NPX)" ]; then \
		echo "npx could not be found."; \
		echo "Set NPX=/path/to/npx or add npx to PATH."; \
		exit 1; \
	fi

check: check-uv check-npx
	$(UV) run ruff format --check .
	$(UV) run ruff check .
	$(UV) run mypy src/
	$(NPX) eslint --max-warnings=0 --ignore-pattern="**/*.min.js" src/

clean: check-uv
	rm -rf $(BUILD_DIR) $(DIST_DIR)
	$(UV) run pyclean

test: check-uv
	$(UV) run pytest

version: check-uv
	$(UV) version --short
