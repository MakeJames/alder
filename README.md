# Alder

Alder is a companion house cleaning,
maintenance and diary manager for busy connected houses.

## Installation and Deployment

This app is currently in active development versions pre 1.0
should be considered unstable or subject to significant change.

Use at your own risk.

TBC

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

### Configuration

Application metadata uses `ALDER_TITLE` and `ALDER_VERSION`, defaulting to
`Alder` and `0.1.0`. Explicit `AppSettings` values supplied to the application
factory take precedence over environment variables, which take precedence over
these defaults. `just dev` loads values from `.env` before starting the app;
the application can also start without a `.env` file.

The development server's `ALDER_HOST` and `ALDER_PORT` settings are runtime
options managed by the justfile and are separate from application metadata.
See [`.env.example`](./.env.example) for the available development settings.
