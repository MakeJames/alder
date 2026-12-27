ALDER_USER ?= alder
ALDER_GROUP ?= alder
ALDER_HOME ?= /opt/alder
ALDER_STATE ?= /var/lib/alder
ALDER_CONFIG ?= /etc/alder
ALDER_PYTHON ?= python3

ALDER_TITLE ?= Alder
ALDER_HOST ?= 127.0.0.1
ALDER_PORT ?= 3080
ALDER_LOG_LEVEL ?= INFO
ALDER_LOG_FORMAT ?= text
ALDER_SERVER_NAME ?=
ALDER_SERVICES ?= web scheduler

SYSTEMD_DIR ?= /etc/systemd/system
NGINX_AVAILABLE ?= /etc/nginx/sites-available
NGINX_ENABLED ?= /etc/nginx/sites-enabled
SUDO ?= sudo
