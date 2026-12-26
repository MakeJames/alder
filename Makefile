PROJECT_VERSION := $(shell uv version --short)

BUILD_DIR := build/deploy
DIST_DIR := dist

UV ?= $(shell command -v uv 2>/dev/null)
NPX ?= $(shell command -v npx 2>/dev/null)

.PHONY:
	build
	check-uv
	clean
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

clean: check-uv
	rm -rf $(BUILD_DIR) $(DIST_DIR)
	$(UV) run pyclean ./

version: check-uv
	$(UV) version --short
