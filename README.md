# Alder

Alder is a companion house cleaning,
maintenance and diary manager for busy connected houses.

## Installation and Deployment

This app is currently in active development versions pre 1.0
should be considered unstable or subject to significant change.

Use at your own risk.

### Deployment

Deployment uses one virtual environment per version under `/opt/alder/releases`.
The `/opt/alder/current` symlink selects the active release. Configuration is
stored in `/etc/alder`; persistent application state belongs in
`/var/lib/alder`.
Web and scheduler are separate systemd units rendered from one shared template,
so either can be enabled independently.
Disabling Alder preserves releases, configuration, and state.

Copy `deploy/local.mk.example` to the ignored `deploy/local.mk` to set local
deployment options. The default installs both services. Select one or both with
`ALDER_SERVICES`:

```bash
make deploy ALDER_SERVICES=web ALDER_SERVER_NAME=alder.example.com
make deploy ALDER_SERVICES=scheduler
make deploy
```

Only a web deployment with `ALDER_SERVER_NAME` set installs and enables the
nginx site. Web listens on `127.0.0.1:3080` by default. Runtime settings are
rendered to `/etc/alder/alder.env`; put credentials in
`/etc/alder/alder.secrets` as `KEY=value` entries. Both files are readable only
by root and the Alder group.

`make deploy` is safe to repeat: it rebuilds and installs the current wheel,
preserves the secrets file, and refreshes the selected services. Use
`make upgrade` to install/activate a release without replacing configuration,
`make rollback RELEASE=<version>` to switch to an installed release, and
`make disable` to stop services and remove the nginx enablement link without
deleting data. `make configure` renders files under `build/deploy` without
installing them.

## Application Structure

Alder is a configurable monolith.
The application is structured as a single package
with several entrypoints for different services.
These entrypoints are defined in the `__main__.py` files of each subpackage.

Each entrypoint runs independently,
but shares the same configuration and database.
It is possible to run both the web application
and the scheduler application on the same machine, or on different machines.

Use the Makefile to build and deploy the application.

### Web Application

The front end web application is served from the `alder.web` package.
Uvicorn run time environment is started dynamically
from the `__main__.py` entrypoint.

```bash
uv run python -m alder.web
```

### Scheduler Application

The scheduler application moves tasks,
or process heavy jobs to a background process.

This moves resource, or time intensive jobs
out from the render path of the web application,
and allows for them to be processed in the background.

```bash
uv run python -m alder.scheduler
```


## Contributing

If you would like to contribute to the project,
please raise an issue or submit a pull request.

## Development

This project uses [uv](https://docs.astral.sh/uv/)
for package management and building.

### Prerequisites

Make sure you have the following installed:
- [make](https://www.gnu.org/software/make/)
- [uv](https://docs.astral.sh/uv/)
- [npm](https://www.npmjs.com/)
- [pre-commit](https://pre-commit.com/)

### Getting started

This project has a [justfile](./justfile)
which contains a number of useful commands for development.

You can run the commands contained in the justfile directly,
or install the just command line tool through uv:

```bash
uv tool install rust-just
```

For available commands run: `uv run just --list`.
