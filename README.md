# Alder

Alder is a companion house cleaning,
maintenance and diary manager for busy connected houses.

## Installation and Deployment

This app is currently in active development versions pre 1.0
should be considered unstable or subject to significant change.

Use at your own risk.

### Deployment

Clone the repository.
Copy `deploy/local.mk.example` to `deploy/local.mk`
to set local deployment options.
By default both web and background services are deployed.
You can deploy the web service, background scheduler, or both with:

```bash
make deploy ALDER_SERVICES=web ALDER_SERVER_NAME=alder.example.com
make deploy ALDER_SERVICES=scheduler
make deploy
```

Set `ALDER_SERVER_NAME` to configure nginx for the web service.
Sensitive information should live outside of vc
and are expected in `/etc/alder/alder.secrets` as `KEY=value` entries.
Deployment preserves existing secrets and state.

See the [CouchDB provisioning guide](docs/guides/couchdb-provisioning.md)
for preparing a database and runtime accounts.

Use `make upgrade`, `make rollback RELEASE=<version>`,
or `make disable` to manage an installation.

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

### Local fixtures

See [the local data guide](local_data/README.md) for fixture definitions,
validation and hydration.

### CouchDB integration tests

See [the integration test guide](tests/integration/README.md)
for running tests against a disposable CouchDB service.

### Application entrypoints

```bash
uv run python -m alder.web        # Web application
uv run python -m alder.scheduler  # Background scheduler
```

### Release verification

Release tags must match the project version,
prefixed with `v` (for example, `v0.1.0`).
The release workflow checks the lockfile,
builds the wheel,
installs it into a clean environment,
and smoke-tests the app outside the checkout.
The validated wheel is retained as a workflow artifact for 90 days.

To reproduce the wheel checks locally:

```bash
REPO="$(pwd)"
uv lock --check
uv build --wheel --out-dir dist
uv venv /tmp/alder-wheel-venv
uv pip install --python /tmp/alder-wheel-venv/bin/python dist/alder-*.whl
cd /tmp
/tmp/alder-wheel-venv/bin/python "$REPO/scripts/smoke_wheel.py"
```
