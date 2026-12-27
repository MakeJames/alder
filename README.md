# Alder

Alder is a companion house cleaning,
maintenance and diary manager for busy connected houses.

## Installation and Deployment

This app is currently in active development versions pre 1.0
should be considered unstable or subject to significant change.

Use at your own risk.

TBC

## Application Structure

Alder is a configurable monolith.
The application is structured as a single package
with several entrypoints for different services.
These entrypoints are defined in the `__main__.py` files of each subpackage.

Each entrypoint runs independently,
but shares the same configuration and database.
It is possible to run both the web application
and the scheduler application on the same machine, or on different machines.

Use the Makefile to configure the deployment configuration.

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
