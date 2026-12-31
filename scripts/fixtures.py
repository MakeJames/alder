"""Validate and extend Alder's development fixtures.

Run from the project with:
    uv run python scripts/fixtures.py --help

Fixture modules must contain a literal list of dictionaries.
Do not import or execute fixture modules to inspect their data.
"""

import ast
import json
import os
import tempfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TextIO
from uuid import uuid4

import click
from pydantic import BaseModel, ValidationError
from pydantic_core import to_jsonable_python

from alder.domain.activity import Activity
from alder.domain.calendar import CalendarEntry
from alder.domain.event import Event
from alder.domain.household import Household, Space
from alder.domain.membership import Member, Membership

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "local_data"

type Record = dict[str, Any]


@dataclass(frozen=True)
class Collection:
    """Describe one fixture list and its authoritative domain model."""

    module: str
    variable: str
    model: type[BaseModel]
    id_field: str
    namespace: str

    @property
    def path(self) -> Path:
        """Resolve the source file."""
        return DATA / f"{self.module}.py"


COLLECTIONS = {
    "households": Collection(
        "households", "HOUSEHOLDS", Household, "household_id", "household"
    ),
    "members": Collection("members", "MEMBERS", Member, "member_id", "member"),
    "memberships": Collection(
        "memberships", "MEMBERSHIPS", Membership, "membership_id", "membership"
    ),
    "spaces": Collection("spaces", "SPACES", Space, "space_id", "space"),
    "activities": Collection(
        "activities", "ACTIVITIES", Activity, "activity_id", "activity"
    ),
    "calendar": Collection(
        "calendar_events",
        "CALENDAR_ENTRIES",
        CalendarEntry,
        "calendar_id",
        "calendar",
    ),
    "events": Collection("events", "EVENTS", Event, "event_id", "event"),
}

type Dataset = dict[str, list[Record]]
CHOICE = click.Choice(list(COLLECTIONS))


def read_list(spec: Collection) -> tuple[str, ast.List, list[Record]]:
    """Read a literal fixture list and its location without executing it."""
    source = spec.path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(spec.path))
    matches = [
        node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == spec.variable
            for target in node.targets
        )
    ]
    if len(matches) != 1 or not isinstance(matches[0], ast.List):
        raise ValueError(f"Expected one literal {spec.variable} list")
    node = matches[0]
    rows = ast.literal_eval(node)
    if not all(isinstance(row, dict) for row in rows):
        raise ValueError("Expected a list of dictionaries")
    return source, node, rows


def load() -> tuple[Dataset, dict[str, str]]:
    """Load all collections, retaining individual file errors."""
    data: Dataset = {}
    errors = {}
    for name, spec in COLLECTIONS.items():
        try:
            _, _, data[name] = read_list(spec)
        except (OSError, SyntaxError, ValueError) as error:
            data[name] = []
            errors[name] = str(error)
    return data, errors


def record_id(name: str, row: Record) -> str | None:
    """Read a record ID, recognising legacy fixture IDs for diagnostics."""
    value = row.get(COLLECTIONS[name].id_field, row.get("id"))
    return value if isinstance(value, str) else None


def index_records(data: Dataset) -> dict[str, dict[str, Record]]:
    """Index all records for cross-document checks."""
    return {
        name: {
            identifier: row
            for row in rows
            if (identifier := record_id(name, row)) is not None
        }
        for name, rows in data.items()
    }


def baseline() -> str:
    """Read the fixed evaluation instant from the local fixture exports."""
    tree = ast.parse((DATA / "__init__.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "DATE_BASE_LINE"
            for target in node.targets
        ):
            value = ast.literal_eval(node.value)
            if isinstance(value, str):
                return value
    raise click.ClickException("DATE_BASE_LINE is missing or not a string")


def validate_record(
    name: str, row: Record
) -> tuple[BaseModel | None, list[str]]:
    """Validate raw data strictly against the real domain model."""
    spec = COLLECTIONS[name]
    issues: list[str] = []
    if name in {"events", "calendar"} and "created" not in row:
        issues.append("created: specify an explicit timestamp in fixtures")
    try:
        model = spec.model.model_validate(row, extra="forbid")
    except ValidationError as error:
        for detail in error.errors():
            field = ".".join(str(part) for part in detail["loc"]) or "record"
            issues.append(f"{field}: {detail['msg']}")
        return None, issues
    return model, issues


def check_references(
    name: str, row: Record, indexes: dict[str, dict[str, Record]]
) -> list[str]:
    """Check document references without enforcing scheduler behaviour."""
    issues: list[str] = []
    household_id = row.get("household_id")

    def find(
        target: str, value: object, field: str, *, same_household: bool = False
    ) -> None:
        if value is None:
            return
        if not isinstance(value, str):
            return  # The model validator reports the incorrect type.
        found = indexes[target].get(value)
        if found is None:
            issues.append(f"{field}: unknown {target} reference {value!r}")
        elif same_household and found.get("household_id") != household_id:
            issues.append(f"{field}: {value!r} belongs to another household")

    if name not in {"households", "members"}:
        find("households", household_id, "household_id")
    if name in {"memberships", "events"}:
        find("members", row.get("member_id"), "member_id")
    if name in {"activities", "calendar"}:
        spaces = row.get("space_ids", [])
        if isinstance(spaces, list):
            for position, value in enumerate(spaces):
                find(
                    "spaces",
                    value,
                    f"space_ids.{position}",
                    same_household=True,
                )
    if name == "events":
        member_id = row.get("member_id")
        if (
            isinstance(member_id, str)
            and member_id in indexes["members"]
            and isinstance(household_id, str)
            and not any(
                membership.get("member_id") == member_id
                and membership.get("household_id") == household_id
                for membership in indexes["memberships"].values()
            )
        ):
            issues.append(
                f"member_id: {member_id!r} has no membership "
                f"in household {household_id!r}"
            )
        find("spaces", row.get("space_id"), "space_id", same_household=True)
        find(
            "events",
            row.get("linked_event_id"),
            "linked_event_id",
            same_household=True,
        )
        subject = row.get("subject_id")
        if isinstance(subject, str):
            targets = [
                target
                for target in ("activities", "calendar")
                if subject in indexes[target]
            ]
            if len(targets) != 1:
                issues.append(
                    f"subject_id: missing or ambiguous reference {subject!r}"
                )
            else:
                find(targets[0], subject, "subject_id", same_household=True)
        # created_by is an actor ID, not necessarily a member ID.
        # occurrence_id groups events; it does not refer to a separate document.
    return issues


def duplicate_ids(data: Dataset) -> set[str]:
    """Detect collisions across the combined document collection."""
    counts = Counter(
        identifier
        for name, rows in data.items()
        for row in rows
        if (identifier := record_id(name, row)) is not None
    )
    return {identifier for identifier, count in counts.items() if count > 1}


def describe(name: str, row: Record, position: int) -> str:
    """Format a stable diagnostic label."""
    label = row.get("name", row.get("display_name", ""))
    return f"{name}[{position}] {record_id(name, row) or '(no ID)'} {label}"


@click.group()
def cli() -> None:
    """Inspect and extend local Alder fixtures."""


@cli.command()
@click.argument("collection", type=CHOICE, required=False)
def validate(collection: str | None) -> None:
    """Validate all collections, or one selected collection."""
    data, errors = load()
    indexes = index_records(data)
    duplicates = duplicate_ids(data)
    failed = 0
    checked = 0
    for name in [collection] if collection else COLLECTIONS:
        if name in errors:
            click.secho(f"{name}: {errors[name]}", fg="red", err=True)
            failed += 1
            continue
        bad = 0
        for position, row in enumerate(data[name]):
            _, issues = validate_record(name, row)
            issues.extend(check_references(name, row, indexes))
            if record_id(name, row) in duplicates:
                issues.append("duplicate document identifier")
            if issues:
                bad += 1
                click.secho(describe(name, row, position), fg="red")
                for issue in issues:
                    click.echo(f"  - {issue}")
        checked += len(data[name])
        failed += bad
        click.secho(
            f"{name}: {len(data[name]) - bad}/{len(data[name])} valid",
            fg="red" if bad else "green",
        )
    click.echo(
        f"Checked {checked} records; {failed} records/files with issues."
    )
    if failed:
        raise click.exceptions.Exit(1)


@cli.command("list")
@click.argument("collection", type=CHOICE)
@click.option("--household", help="Filter household-scoped records by ID.")
def list_records(collection: str, household: str | None) -> None:
    """List identifiers and labels for use when creating references."""
    if household and collection in {"households", "members"}:
        raise click.ClickException("This collection is not household-scoped.")
    data, errors = load()
    if collection in errors:
        raise click.ClickException(errors[collection])
    for row in data[collection]:
        if household and row.get("household_id") != household:
            continue
        label = row.get("name", row.get("display_name", ""))
        if collection == "memberships":
            label = f"{row.get('member_id')} | {row.get('membership_event')}"
        click.echo(f"{record_id(collection, row)}  {label}")


@cli.command()
@click.argument("collection", type=CHOICE)
def schema(collection: str) -> None:
    """Print the current domain model's JSON schema."""
    click.echo(
        json.dumps(COLLECTIONS[collection].model.model_json_schema(), indent=4)
    )


def template(spec: Collection) -> Record:
    """Build an editable JSON template directly from a domain model."""
    result: Record = {}
    for name, field in spec.model.model_fields.items():
        if name == spec.id_field:
            result[name] = f"{spec.namespace}-{uuid4()}"
        elif name == "created":
            result[name] = baseline()
        elif field.is_required():
            result[name] = None
        else:
            result[name] = to_jsonable_python(
                field.get_default(call_default_factory=True)
            )
    return result


def python_value(value: object, indent: int = 0) -> str:
    """Render JSON-compatible values as readable Python literals."""
    if isinstance(value, dict):
        if not value:
            return "{}"
        body = [
            f"{' ' * (indent + 4)}{json.dumps(k)}: "
            f"{python_value(v, indent + 4)},"
            for k, v in value.items()
        ]
        return "{\n" + "\n".join(body) + "\n" + " " * indent + "}"
    if isinstance(value, list):
        if not value:
            return "[]"
        body = [
            " " * (indent + 4) + python_value(v, indent + 4) + ","
            for v in value
        ]
        return "[\n" + "\n".join(body) + "\n" + " " * indent + "]"
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    return repr(value)


def append_records(spec: Collection, records: list[Record]) -> None:
    """Append to an existing multiline list without reformatting its content.

    Fixture lists use a final trailing comma and a standalone closing bracket.
    Refuse other layouts rather than guessing how to rewrite them.
    """
    if spec.path.exists():
        source, node, existing = read_list(spec)
        lines = source.splitlines(keepends=True)
        if node.end_lineno is None:
            raise ValueError("Cannot locate closing bracket")
        closing = node.end_lineno - 1
        if lines[closing].strip() != "]":
            raise ValueError("Expected the closing bracket on its own line")
        prefix = "".join(lines[:closing])
        suffix = "".join(lines[closing:])
    else:
        source, existing = "", []
        prefix = (
            f'"""Representative {spec.module} fixtures."""\n\n'
            f"{spec.variable} = [\n"
        )
        suffix = "]\n"
    patch = "".join("    " + python_value(row, 4) + ",\n" for row in records)
    updated = prefix + patch + suffix
    # Parsing fails safely if a trailing comma is missing.
    tree = ast.parse(updated)
    matches = [
        node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(t, ast.Name) and t.id == spec.variable
            for t in node.targets
        )
    ]
    if len(matches) != 1 or ast.literal_eval(matches[0]) != existing + records:
        raise ValueError("Append verification failed; no file changed")

    # A temporary sibling prevents a partial write on interruption.
    fd, filename = tempfile.mkstemp(dir=spec.path.parent, prefix=".fixtures-")
    temporary = Path(filename)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(updated)
        current = (
            spec.path.read_text(encoding="utf-8") if spec.path.exists() else ""
        )
        if current != source:
            raise ValueError("Fixture changed during append; retry")
        if spec.path.exists():
            temporary.chmod(spec.path.stat().st_mode & 0o777)
        else:
            temporary.chmod(0o644)
        os.replace(temporary, spec.path)
    finally:
        temporary.unlink(missing_ok=True)


@cli.command()
@click.argument("collection", type=CHOICE)
@click.option(
    "--input", "input_file", type=click.File("r"), help="JSON file or -."
)
@click.option("--dry-run", is_flag=True, help="Validate without writing.")
@click.option("--yes", is_flag=True, help="Skip the write confirmation.")
def add(
    collection: str, input_file: TextIO | None, dry_run: bool, yes: bool
) -> None:  # noqa: PLR0912
    """Add one record, or an array of records, to a fixture list."""
    spec = COLLECTIONS[collection]
    data, errors = load()
    for name, error in errors.items():
        # A new events.py can be created before it is exported by __init__.
        if name == "events" and not COLLECTIONS[name].path.exists():
            continue
        raise click.ClickException(f"Cannot inspect {name}: {error}")
    try:
        if input_file is None:
            edited = click.edit(
                json.dumps(template(spec), indent=4), extension=".json"
            )
            if edited is None:
                click.echo("No changes.")
                return
            payload = json.loads(edited)
        else:
            payload = json.load(input_file)
    except (ValueError, OSError) as error:
        raise click.ClickException(f"Unable to read input: {error}") from error
    incoming = payload if isinstance(payload, list) else [payload]
    if not incoming or not all(isinstance(row, dict) for row in incoming):
        raise click.ClickException(
            "Expected an object or non-empty array of objects"
        )
    prepared = []
    for row in incoming:
        row.setdefault(spec.id_field, f"{spec.namespace}-{uuid4()}")
        if collection in {"calendar", "events"} and "created" not in row:
            row["created"] = baseline()
        model, issues = validate_record(collection, row)
        if issues:
            raise click.ClickException(
                f"{record_id(collection, row)}:\n  " + "\n  ".join(issues)
            )
        # Normalise explicit input without expanding defaults.
        if model is None:
            raise click.ClickException("Validation failed")
        prepared.append(model.model_dump(mode="json", exclude_unset=True))
    data[collection].extend(prepared)
    indexes = index_records(data)
    duplicates = duplicate_ids(data)
    for row in prepared:
        issues = check_references(collection, row, indexes)
        if record_id(collection, row) in duplicates:
            issues.append("duplicate document identifier")
        if issues:
            raise click.ClickException(
                f"{record_id(collection, row)}:\n  " + "\n  ".join(issues)
            )

    click.echo(json.dumps(prepared, indent=4, ensure_ascii=False))
    if dry_run:
        click.echo("Validated; no changes written.")
        return
    if not yes and not click.confirm(
        f"Append {len(prepared)} record(s) to {spec.path.name}?"
    ):
        click.echo("No changes.")
        return
    try:
        append_records(spec, prepared)
    except (OSError, SyntaxError, ValueError) as error:
        raise click.ClickException(f"Unable to append: {error}") from error
    click.secho(
        f"Added {len(prepared)} record(s) to {spec.path.name}.", fg="green"
    )


if __name__ == "__main__":
    cli()
