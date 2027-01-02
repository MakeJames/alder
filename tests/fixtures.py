"""Access the committed development data from tests."""

from collections.abc import Sequence
from typing import Any

from pydantic import TypeAdapter

from alder.persistence.document import Document
from alder.persistence.fixtures import Fixtures, Record, fixture_id
from alder.persistence.fixtures import load_fixtures as resolve_fixtures
from alder.persistence.mapping import EVENT_MAPPER
from alder.presentation.models import HomeSelection
from local_data import HOME_SELECTIONS, HOUSEHOLDS, UNASSIGNED_MEMBERS

HOME_SELECTION_ADAPTER = TypeAdapter(HomeSelection)
STRING_LIST = TypeAdapter(list[str])
RECORD_LIST = TypeAdapter(list[Record])


def load_fixtures(
    households: Sequence[Record] = HOUSEHOLDS,
    unassigned_members: Sequence[Record] = UNASSIGNED_MEMBERS,
) -> Fixtures:
    """Load development domain records."""
    return resolve_fixtures(households, unassigned_members)


def domain_documents() -> list[Document]:
    """Return fresh development documents."""
    return load_fixtures().documents()


def event_documents() -> list[Document]:
    """Return the recorded event documents."""
    return list(map(EVENT_MAPPER.to_document, load_fixtures().events))


def selection_for(definition: Record, selection: Record) -> HomeSelection:
    """Resolve a presentation-only example using its household definition."""
    household = definition["key"]
    data = dict(selection)
    if any(key.endswith(("_id", "_ids")) for key in data):
        raise ValueError("Use fixture references instead of explicit IDs")
    activities = {
        row["key"]: fixture_id("activity", row["key"], household)
        for row in definition.get("activities", [])
    }
    subjects = {
        **{f"activity:{key}": value for key, value in activities.items()},
        **{
            f"calendar:{row['key']}": fixture_id(
                "calendar", row["key"], household
            )
            for row in definition.get("calendar_entries", [])
        },
    }
    keys = STRING_LIST.validate_python(data.pop("activities", []))
    if any(key not in activities for key in keys):
        raise ValueError("Unknown activity reference")
    data["activity_ids"] = [activities[key] for key in keys]
    context: list[dict[str, Any]] = []
    for raw_item in RECORD_LIST.validate_python(data.pop("context", [])):
        item = dict(raw_item)
        if any(key.endswith(("_id", "_ids")) for key in item):
            raise ValueError("Use fixture references instead of explicit IDs")
        if (reference := item.pop("reference", None)) is not None:
            if not isinstance(reference, str) or reference not in subjects:
                raise ValueError("Unknown context reference")
            item["reference_id"] = subjects[reference]
        context.append(item)
    data["context"] = context
    data["household_id"] = fixture_id("household", household)
    return HOME_SELECTION_ADAPTER.validate_python(data, extra="forbid")


def home_selections() -> tuple[HomeSelection, ...]:
    """Return the validated presentation examples."""
    return tuple(
        selection_for(definition, HOME_SELECTIONS[definition["key"]])
        for definition in HOUSEHOLDS
        if definition["key"] in HOME_SELECTIONS
    )
