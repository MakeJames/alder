"""Hydrate static development fixtures into domain objects."""

import re
from dataclasses import dataclass, field
from typing import Any
from uuid import NAMESPACE_URL, uuid5

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

from alder.domain.activity import Activity
from alder.domain.calendar import CalendarEntry
from alder.domain.event import Event
from alder.domain.household import Household, Space
from alder.domain.identifier import IdentifierNamespace, format_identifier
from alder.domain.membership import Member, Membership
from alder.persistence.document import Document
from alder.persistence.mapping import (
    ACTIVITY_MAPPER,
    EVENT_MAPPER,
    HOUSEHOLD_MAPPER,
    MEMBER_MAPPER,
    SPACE_MAPPER,
)
from alder.presentation.models import HomeSelection
from local_data import HOUSEHOLDS, UNASSIGNED_MEMBERS

type Record = dict[str, Any]

HOME_SELECTION_ADAPTER = TypeAdapter(HomeSelection)


class HouseholdDefinition(BaseModel):
    """The source data for one household.

    Attributes:
        key: The stable household key.
        name: The household name.
        timezone: The household timezone.
        members: Member definitions with globally unique keys.
        memberships: Membership events referencing member keys.
        spaces: Household space definitions.
        activities: Activities referencing space keys.
        calendar_entries: Occasions referencing space keys.
        events: Recorded observations and activities.
        home_selection: An optional example home selection.

    """

    model_config = ConfigDict(extra="forbid")

    key: str
    name: str
    timezone: str | None = None
    members: list[Record] = Field(default_factory=list)
    memberships: list[Record] = Field(default_factory=list)
    spaces: list[Record] = Field(default_factory=list)
    activities: list[Record] = Field(default_factory=list)
    calendar_entries: list[Record] = Field(default_factory=list)
    events: list[Record] = Field(default_factory=list)
    home_selection: Record | None = None


@dataclass
class Fixtures:
    """Domain objects generated from fixture definitions.

    Attributes:
        households: Validated household models.
        members: Validated members, including those without memberships.
        memberships: Recorded membership events.
        spaces: Household spaces.
        activities: Household activities.
        calendar_entries: Calendar entries.
        events: Recorded events.
        home_selections: Example home selections.

    """

    households: list[Household] = field(default_factory=list)
    members: list[Member] = field(default_factory=list)
    memberships: list[Membership] = field(default_factory=list)
    spaces: list[Space] = field(default_factory=list)
    activities: list[Activity] = field(default_factory=list)
    calendar_entries: list[CalendarEntry] = field(default_factory=list)
    events: list[Event] = field(default_factory=list)
    home_selections: list[HomeSelection] = field(default_factory=list)

    def documents(self) -> list[Document]:
        """Map domain objects supported by the document stores.

        Returns:
            Fresh documents suitable for seeding a document client.

        """
        return [
            *map(HOUSEHOLD_MAPPER.to_document, self.households),
            *map(MEMBER_MAPPER.to_document, self.members),
            *map(SPACE_MAPPER.to_document, self.spaces),
            *map(ACTIVITY_MAPPER.to_document, self.activities),
            *map(EVENT_MAPPER.to_document, self.events),
        ]


def fixture_id(namespace: str, key: str, household: str = "") -> str:
    """Generate a stable namespaced identifier for a fixture key.

    Args:
        namespace: The domain object type.
        key: The fixture key.
        household: The owning household key for scoped objects.

    Returns:
        A deterministic identifier independent of record order.

    Raises:
        ValueError: If the namespace, fixture key or household key is invalid.

    """
    for value in (key, household) if household else (key,):
        if not isinstance(value, str) or not re.fullmatch(
            r"[a-z0-9]+(?:-[a-z0-9]+)*", value
        ):
            raise ValueError(f"Invalid fixture key: {value!r}")
    path = f"alder/fixtures/{namespace}/{household}/{key}"
    return format_identifier(
        IdentifierNamespace(namespace), uuid5(NAMESPACE_URL, path)
    )


def index_records(
    rows: list[Record], namespace: str, household: str = ""
) -> dict[str, str]:
    """Index fixture keys and reject duplicate or explicit identifiers."""
    indexed = {}
    for row in rows:
        key = row.get("key")
        if not isinstance(key, str):
            raise ValueError(f"Invalid {namespace} key: {key!r}")
        identifier = fixture_id(namespace, key, household)
        if key in indexed:
            raise ValueError(f"Duplicate {namespace} key: {key!r}")
        reject_ids(row)
        indexed[key] = identifier
    return indexed


def reject_ids(row: Record) -> None:
    """Require symbolic references instead of explicit domain IDs."""
    if any(name.endswith(("_id", "_ids")) for name in row):
        raise ValueError("Use fixture references instead of explicit IDs")


def resolve(index: dict[str, str], key: str, namespace: str) -> str:
    """Resolve a reference to a declared fixture key."""
    if not isinstance(key, str) or key not in index:
        raise ValueError(f"Unknown {namespace} reference: {key!r}")
    return index[key]


def fields(row: Record) -> Record:
    """Copy the domain fields from a fixture record."""
    return {key: value for key, value in row.items() if key != "key"}


def space_fields(row: Record, spaces: dict[str, str]) -> Record:
    """Resolve the ordered space references in a fixture record."""
    data = fields(row)
    data["space_ids"] = [
        resolve(spaces, ref, "space")
        for ref in TypeAdapter(list[str]).validate_python(
            data.pop("spaces", [])
        )
    ]
    return data


def hydrate_household(
    definition: HouseholdDefinition,
    fixtures: Fixtures,
    members: dict[str, str],
) -> None:
    """Resolve household relationships and validate the domain objects."""
    key = definition.key
    household_id = fixture_id("household", key)
    fixtures.households.append(
        Household(
            household_id=household_id,
            name=definition.name,
            timezone=definition.timezone,
        )
    )

    spaces = index_records(definition.spaces, "space", key)
    activities = index_records(definition.activities, "activity", key)
    calendar = index_records(definition.calendar_entries, "calendar", key)
    events = index_records(definition.events, "event", key)
    memberships = index_records(definition.memberships, "membership", key)
    subjects = {
        **{f"activity:{k}": v for k, v in activities.items()},
        **{f"calendar:{k}": v for k, v in calendar.items()},
    }
    household_members = {}

    for row in definition.memberships:
        data = fields(row)
        member = data.pop("member", None)
        member_id = resolve(members, member, "member")
        household_members[member] = member_id
        fixtures.memberships.append(
            Membership.model_validate(
                dict(
                    data,
                    membership_id=memberships[row["key"]],
                    household_id=household_id,
                    member_id=member_id,
                ),
                extra="forbid",
            )
        )
    for row in definition.spaces:
        fixtures.spaces.append(
            Space.model_validate(
                dict(
                    fields(row),
                    space_id=spaces[row["key"]],
                    household_id=household_id,
                ),
                extra="forbid",
            )
        )
    for row in definition.activities:
        data = space_fields(row, spaces)
        fixtures.activities.append(
            Activity.model_validate(
                dict(
                    data,
                    activity_id=activities[row["key"]],
                    household_id=household_id,
                ),
                extra="forbid",
            )
        )
    for row in definition.calendar_entries:
        data = space_fields(row, spaces)
        if "created" not in data:
            raise ValueError("Calendar fixtures require a creation timestamp")
        fixtures.calendar_entries.append(
            CalendarEntry.model_validate(
                dict(
                    data,
                    calendar_id=calendar[row["key"]],
                    household_id=household_id,
                ),
                extra="forbid",
            )
        )

    for row in definition.events:
        data = fields(row)
        if "created" not in data:
            raise ValueError("Event fixtures require a creation timestamp")
        for field_name, index in (
            ("space", spaces),
            ("subject", subjects),
            ("linked_event", events),
            ("member", household_members),
        ):
            reference = data.pop(field_name, None)
            if reference is not None:
                data[field_name + "_id"] = resolve(index, reference, field_name)
        occurrence = data.pop("occurrence", None)
        if occurrence is not None:
            data["occurrence_id"] = fixture_id("occurrence", occurrence, key)
        actor = data.get("created_by")
        if isinstance(actor, str) and actor.startswith("member:"):
            data["created_by"] = resolve(
                members, actor.removeprefix("member:"), "member"
            )
        fixtures.events.append(
            Event.model_validate(
                dict(
                    data, event_id=events[row["key"]], household_id=household_id
                ),
                extra="forbid",
            )
        )

    if definition.home_selection is not None:
        data = dict(definition.home_selection)
        reject_ids(data)
        data["household_id"] = household_id
        data["activity_ids"] = [
            resolve(activities, ref, "activity")
            for ref in TypeAdapter(list[str]).validate_python(
                data.pop("activities", [])
            )
        ]
        context = []
        for raw_item in TypeAdapter(list[Record]).validate_python(
            data.pop("context", [])
        ):
            item = dict(raw_item)
            reject_ids(item)
            reference = item.pop("reference", None)
            if reference is not None:
                item["reference_id"] = resolve(subjects, reference, "context")
            context.append(item)
        data["context"] = context
        fixtures.home_selections.append(
            HOME_SELECTION_ADAPTER.validate_python(data, extra="forbid")
        )


def load_fixtures(
    households: tuple[Record, ...] = HOUSEHOLDS,
    unassigned_members: list[Record] = UNASSIGNED_MEMBERS,
) -> Fixtures:
    """Resolve fixture keys and validate all domain records.

    Args:
        households: Static household definitions.
        unassigned_members: Member definitions outside a household.

    Returns:
        A fresh set of domain objects and home selections.

    Raises:
        ValueError: If keys or references are invalid.
        ValidationError: If fields fail domain validation.

    """
    definitions = [
        HouseholdDefinition.model_validate(row) for row in households
    ]
    index_records([{"key": d.key} for d in definitions], "household")
    rows = [
        *unassigned_members,
        *(row for d in definitions for row in d.members),
    ]
    members = index_records(rows, "member")
    fixtures = Fixtures()
    fixtures.members.extend(
        Member.model_validate(
            dict(fields(row), member_id=members[row["key"]]), extra="forbid"
        )
        for row in rows
    )
    for definition in definitions:
        hydrate_household(definition, fixtures, members)
    return fixtures


def domain_documents() -> list[Document]:
    """Return fresh development documents for seeding a client."""
    return load_fixtures().documents()


def home_selections() -> tuple[HomeSelection, ...]:
    """Return the validated example home selections."""
    return tuple(load_fixtures().home_selections)


def event_documents() -> list[Document]:
    """Return the recorded event documents."""
    return list(map(EVENT_MAPPER.to_document, load_fixtures().events))
