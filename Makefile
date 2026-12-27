include deploy/defaults.mk
-include deploy/local.mk

UV ?= $(shell command -v uv 2>/dev/null)

PROJECT_VERSION := $(shell $(UV) version --short 2>/dev/null)
BUILD_DIR := build/deploy
DIST_DIR := dist

RELEASES_DIR := $(ALDER_HOME)/releases
RELEASE_DIR := $(RELEASES_DIR)/$(PROJECT_VERSION)
VENV := $(RELEASE_DIR)/.venv
CURRENT := $(ALDER_HOME)/current

.PHONY: \
	build \
	check-uv \
	clean \
	configure \
	install-user \
	install \
	install-config \
	activate \
	enable \
	deploy \
	upgrade \
	rollback \
	disable \
	version

build: check-uv
	mkdir -p $(DIST_DIR)
	$(UV) build --wheel --clear --out-dir $(DIST_DIR)

check-uv:
	@if [ -z "$(UV)" ] || [ ! -x "$(UV)" ]; then \
		echo "uv could not be found."; \
		echo "Set UV=/path/to/uv or add uv to PATH."; \
		exit 1; \
	fi

version: check-uv
	$(UV) version --short

clean: check-uv
	rm -rf $(BUILD_DIR) $(DIST_DIR)
	$(UV) run pyclean ./

configure:
	@mkdir -p "$(BUILD_DIR)"
	@test -n "$(strip $(ALDER_SERVICES))" || { \
		echo "ALDER_SERVICES must include web, scheduler, or both."; exit 1; \
	}
	@for service in $(ALDER_SERVICES); do \
		case "$$service" in web|scheduler) ;; \
			*) echo "Unknown Alder service: $$service"; exit 1 ;; \
		esac; \
		sed \
			-e 's|@USER@|$(ALDER_USER)|g' \
			-e 's|@GROUP@|$(ALDER_GROUP)|g' \
			-e 's|@STATE@|$(ALDER_STATE)|g' \
			-e 's|@CONFIG@|$(ALDER_CONFIG)|g' \
			-e 's|@CURRENT@|$(CURRENT)|g' \
			-e "s|@SERVICE@|$$service|g" \
			deploy/alder.service.in > "$(BUILD_DIR)/alder-$$service.service" || exit 1; \
	done
	@title=$$(printf '%s' '$(subst ','"'"',$(ALDER_TITLE))' | sed 's/[\\&|]/\\&/g'); \
	sed \
		-e "s|@TITLE@|$$title|g" \
		-e 's|@HOST@|$(ALDER_HOST)|g' \
		-e 's|@PORT@|$(ALDER_PORT)|g' \
		-e 's|@LOG_LEVEL@|$(ALDER_LOG_LEVEL)|g' \
		-e 's|@LOG_FORMAT@|$(ALDER_LOG_FORMAT)|g' \
		deploy/alder.env.in > "$(BUILD_DIR)/alder.env"
	@if [ -n "$(ALDER_SERVER_NAME)" ] && \
		echo " $(ALDER_SERVICES) " | grep -q " web "; then \
		sed \
			-e 's|@SERVER_NAME@|$(ALDER_SERVER_NAME)|g' \
			-e 's|@HOST@|$(if $(findstring :,$(ALDER_HOST)),[$(ALDER_HOST)],$(ALDER_HOST))|g' \
			-e 's|@PORT@|$(ALDER_PORT)|g' \
			deploy/alder.nginx.in > "$(BUILD_DIR)/alder.nginx"; \
	else \
		rm -f "$(BUILD_DIR)/alder.nginx"; \
	fi

install-user:
	@if ! getent group "$(ALDER_GROUP)" >/dev/null; then \
		$(SUDO) groupadd --system "$(ALDER_GROUP)"; \
	fi
	@if ! id -u "$(ALDER_USER)" >/dev/null 2>&1; then \
		$(SUDO) useradd --system --gid "$(ALDER_GROUP)" \
			--home-dir "$(ALDER_STATE)" --no-create-home \
			--shell /usr/sbin/nologin "$(ALDER_USER)"; \
	fi

install: build install-user
	$(SUDO) install -d -o root -g root "$(RELEASES_DIR)" "$(RELEASE_DIR)"
	$(SUDO) install -d -o "$(ALDER_USER)" -g "$(ALDER_GROUP)" "$(ALDER_STATE)"
	$(SUDO) $(UV) venv --allow-existing --python "$(ALDER_PYTHON)" "$(VENV)"
	$(SUDO) $(UV) pip install --python "$(VENV)" --reinstall \
		$(DIST_DIR)/alder-*.whl

install-config: configure install-user
	$(SUDO) install -d -o root -g "$(ALDER_GROUP)" -m 0750 \
		"$(ALDER_CONFIG)"
	$(SUDO) install -o root -g "$(ALDER_GROUP)" -m 0640 \
		"$(BUILD_DIR)/alder.env" "$(ALDER_CONFIG)/alder.env"
	@if [ ! -e "$(ALDER_CONFIG)/alder.secrets" ]; then \
		$(SUDO) install -o root -g "$(ALDER_GROUP)" -m 0640 \
			/dev/null "$(ALDER_CONFIG)/alder.secrets"; \
	fi
	$(SUDO) chmod 0640 "$(ALDER_CONFIG)/alder.secrets"
	$(SUDO) chown root:"$(ALDER_GROUP)" "$(ALDER_CONFIG)/alder.secrets"
	@for service in $(ALDER_SERVICES); do \
		$(SUDO) install -o root -g root -m 0644 \
			"$(BUILD_DIR)/alder-$$service.service" \
			"$(SYSTEMD_DIR)/alder-$$service.service" || exit 1; \
	done
	@if [ -f "$(BUILD_DIR)/alder.nginx" ]; then \
		$(SUDO) install -d "$(NGINX_AVAILABLE)" "$(NGINX_ENABLED)"; \
		$(SUDO) install -o root -g root -m 0644 \
			"$(BUILD_DIR)/alder.nginx" "$(NGINX_AVAILABLE)/alder"; \
	elif [ -e "$(NGINX_AVAILABLE)/alder" ] || \
		[ -L "$(NGINX_AVAILABLE)/alder" ]; then \
		$(SUDO) rm "$(NGINX_AVAILABLE)/alder"; \
	fi

activate:
	@test -d "$(RELEASE_DIR)" || { \
		echo "Release $(PROJECT_VERSION) is not installed."; exit 1; \
	}
	$(SUDO) ln -sfn "$(RELEASE_DIR)" "$(CURRENT)"

enable: install-config
	$(SUDO) systemctl daemon-reload
	@for service in web scheduler; do \
		case " $(ALDER_SERVICES) " in \
			*" $$service "*) \
				$(SUDO) systemctl enable "alder-$$service.service" || exit 1; \
				$(SUDO) systemctl restart "alder-$$service.service" || exit 1 ;; \
			*) \
				if $(SUDO) systemctl is-active --quiet "alder-$$service.service"; then \
					$(SUDO) systemctl stop "alder-$$service.service" || exit 1; \
				fi; \
				if $(SUDO) systemctl is-enabled --quiet "alder-$$service.service"; then \
					$(SUDO) systemctl disable "alder-$$service.service" || exit 1; \
				fi ;; \
		esac; \
	done
	@if [ -f "$(BUILD_DIR)/alder.nginx" ]; then \
		$(SUDO) ln -sfn "$(NGINX_AVAILABLE)/alder" \
			"$(NGINX_ENABLED)/alder"; \
		$(SUDO) nginx -t && $(SUDO) systemctl reload nginx; \
	elif [ -L "$(NGINX_ENABLED)/alder" ]; then \
		$(SUDO) rm "$(NGINX_ENABLED)/alder"; \
		$(SUDO) nginx -t && $(SUDO) systemctl reload nginx; \
	fi

deploy:
	$(MAKE) install
	$(MAKE) install-config
	$(MAKE) activate
	$(MAKE) enable

upgrade:
	$(MAKE) install
	$(MAKE) activate
	@for service in $(ALDER_SERVICES); do \
		if $(SUDO) systemctl is-active --quiet "alder-$$service.service"; then \
			$(SUDO) systemctl restart "alder-$$service.service" || exit 1; \
		fi; \
	done

rollback:
	@test -n "$(RELEASE)" || { echo "RELEASE is required."; exit 1; }
	@test -d "$(RELEASES_DIR)/$(RELEASE)" || { \
		echo "Release $(RELEASE) is not installed."; exit 1; \
	}
	$(SUDO) ln -sfn "$(RELEASES_DIR)/$(RELEASE)" "$(CURRENT)"
	@for service in web scheduler; do \
		if $(SUDO) systemctl is-active --quiet "alder-$$service.service"; then \
			$(SUDO) systemctl restart "alder-$$service.service" || exit 1; \
		fi; \
	done

disable:
	@for service in web scheduler; do \
		if $(SUDO) systemctl is-active --quiet "alder-$$service.service"; then \
			$(SUDO) systemctl stop "alder-$$service.service" || exit 1; \
		fi; \
		if $(SUDO) systemctl is-enabled --quiet "alder-$$service.service"; then \
			$(SUDO) systemctl disable "alder-$$service.service" || exit 1; \
		fi; \
	done
	@if [ -L "$(NGINX_ENABLED)/alder" ]; then \
		$(SUDO) rm "$(NGINX_ENABLED)/alder"; \
		$(SUDO) nginx -t && $(SUDO) systemctl reload nginx; \
	fi
