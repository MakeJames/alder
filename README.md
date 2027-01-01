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

`local_data/` contains one static definition per household,
with members, memberships, spaces, activities, calendar entries,
events and an optional home selection.
Members without household membership are defined separately.

Use readable, stable keys in place of document IDs.
Member keys are global;
other keys are scoped to the household and record type.
The development loader generates deterministic namespaced IDs,
resolves references and validates the domain objects.
Display names can change without changing the keys.

For example, a household can define a space and activity:

```python
HOUSEHOLD = {
    "key": "example",
    "name": "Example home",
    "spaces": [{"key": "kitchen", "display_name": "Kitchen"}],
    "activities": [
        {
            "key": "reset-kitchen",
            "name": "Reset the kitchen",
            "spaces": ["kitchen"],
        },
    ],
}
```

Use `member`, `space`, `spaces`, `linked_event` and `occurrence`
for fixture references.
Event subjects use `activity:<key>` or `calendar:<key>`.
Use `member:<key>` for an event created by a member,
or an actor identifier for a system event.
Home selections use `activities` and typed context `reference` keys.
Events and calendar entries require explicit creation timestamps.

Run `uv run just test` to validate the fixture definitions.
`scripts/fixture_loader.py` provides `load_fixtures()`
to produce all domain models and home selections.
Its `documents()` method maps the models supported by the existing stores
to fresh documents for seeding a client.
Membership and calendar documents can be added when their stores exist.

For example, hydrate a home view against the committed fixtures:

```python
from alder.persistence.memory import InMemoryDocumentClient
from alder.presentation.hydration import hydrate_home
from scripts.fixture_loader import domain_documents, home_selections

client = InMemoryDocumentClient(domain_documents())
view = hydrate_home(client, home_selections()[0])
```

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
