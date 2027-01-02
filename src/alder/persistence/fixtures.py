"""Resolve fixture definitions into validated domain objects."""

import re
from collections.abc import Sequence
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
    CALENDAR_MAPPER,
    EVENT_MAPPER,
    HOUSEHOLD_MAPPER,
    MEMBER_MAPPER,
    MEMBERSHIP_MAPPER,
    SPACE_MAPPER,
)

type Record = dict[str, Any]

_STRING_LIST = TypeAdapter(list[str])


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

    """

    households: list[Household] = field(default_factory=list)
    members: list[Member] = field(default_factory=list)
    memberships: list[Membership] = field(default_factory=list)
    spaces: list[Space] = field(default_factory=list)
    activities: list[Activity] = field(default_factory=list)
    calendar_entries: list[CalendarEntry] = field(default_factory=list)
    events: list[Event] = field(default_factory=list)

    def documents(self) -> list[Document]:
        """Map the domain objects to their persisted documents.

        Returns:
            Fresh documents suitable for seeding a document client.

        """
        return [
            *map(HOUSEHOLD_MAPPER.to_document, self.households),
            *map(MEMBER_MAPPER.to_document, self.members),
            *map(MEMBERSHIP_MAPPER.to_document, self.memberships),
            *map(SPACE_MAPPER.to_document, self.spaces),
            *map(ACTIVITY_MAPPER.to_document, self.activities),
            *map(CALENDAR_MAPPER.to_document, self.calendar_entries),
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


_SCOPED_COLLECTIONS = {
    "memberships": "membership",
    "spaces": "space",
    "activities": "activity",
    "calendar_entries": "calendar",
    "events": "event",
}


class _FixtureIndex:
    """Index symbolic identities before resolving references."""

    def __init__(self) -> None:
        """Initialise an empty index."""
        self._ids: dict[tuple[str, str, str], str] = {}

    def register(
        self, rows: Sequence[Record], namespace: str, household: str = ""
    ) -> None:
        """Register a collection of fixture keys within its scope.

        Args:
            rows: Fixture records.
            namespace: The record namespace.
            household: The owning household key for scoped records.

        Raises:
            ValueError: If a key is invalid or duplicated,
                or an explicit identifier is supplied.

        """
        for row in rows:
            key = row.get("key")
            if not isinstance(key, str):
                raise ValueError(f"Invalid {namespace} key: {key!r}")
            identity = (namespace, household, key)
            if identity in self._ids:
                raise ValueError(f"Duplicate {namespace} key: {key!r}")
            if any(name.endswith(("_id", "_ids")) for name in row):
                raise ValueError(
                    "Use fixture references instead of explicit IDs"
                )
            self._ids[identity] = fixture_id(namespace, key, household)

    def resolve(
        self,
        namespace: str,
        key: object,
        household: str = "",
        *,
        label: str | None = None,
    ) -> str:
        """Resolve a declared key within its namespace and household.

        Args:
            namespace: The referenced record namespace.
            key: The symbolic reference.
            household: The owning household key for scoped records.
            label: The relationship name used in errors.

        Returns:
            The referenced identifier.

        Raises:
            ValueError: If the reference is unknown.

        """
        if isinstance(key, str):
            identifier = self._ids.get((namespace, household, key))
            if identifier is not None:
                return identifier
        raise ValueError(f"Unknown {label or namespace} reference: {key!r}")

    def subject(self, key: object, household: str) -> str:
        """Resolve an activity or calendar reference."""
        if isinstance(key, str):
            namespace, _, reference = key.partition(":")
            if namespace in ("activity", "calendar"):
                return self.resolve(
                    namespace, reference, household, label="subject"
                )
        raise ValueError(f"Unknown subject reference: {key!r}")

    def fields(
        self, row: Record, namespace: str, household: str = ""
    ) -> Record:
        """Copy model fields and replace the symbolic identity."""
        data = {key: value for key, value in row.items() if key != "key"}
        data[f"{namespace}_id"] = self.resolve(namespace, row["key"], household)
        if household:
            data["household_id"] = self.resolve("household", household)
        return data


def _space_fields(index: _FixtureIndex, data: Record, household: str) -> Record:
    """Resolve an ordered list of space references."""
    data["space_ids"] = [
        index.resolve("space", ref, household)
        for ref in _STRING_LIST.validate_python(data.pop("spaces", []))
    ]
    return data


def _require_created(data: Record) -> Record:
    """Require the original creation timestamp for a recorded object."""
    if "created" not in data:
        raise ValueError("Recorded fixtures require a creation timestamp")
    return data


def _membership_fields(
    index: _FixtureIndex, row: Record, household: str
) -> Record:
    """Resolve the member associated with a membership event."""
    data = index.fields(row, "membership", household)
    data["member_id"] = index.resolve("member", data.pop("member", None))
    return data


def _event_fields(
    index: _FixtureIndex, row: Record, household: str, member_ids: set[str]
) -> Record:
    """Resolve an event's optional relationships and creator."""
    data = _require_created(index.fields(row, "event", household))
    for field_name, namespace in (
        ("space", "space"),
        ("linked_event", "event"),
    ):
        reference = data.pop(field_name, None)
        if reference is not None:
            data[field_name + "_id"] = index.resolve(
                namespace, reference, household, label=field_name
            )
    if (subject := data.pop("subject", None)) is not None:
        data["subject_id"] = index.subject(subject, household)
    if (member := data.pop("member", None)) is not None:
        member_id = index.resolve("member", member)
        if member_id not in member_ids:
            raise ValueError(f"Unknown member reference: {member!r}")
        data["member_id"] = member_id
    if (occurrence := data.pop("occurrence", None)) is not None:
        data["occurrence_id"] = fixture_id("occurrence", occurrence, household)
    actor = data.get("created_by")
    if isinstance(actor, str) and actor.startswith("member:"):
        data["created_by"] = index.resolve(
            "member", actor.removeprefix("member:")
        )
    return data


def _hydrate_household(
    definition: HouseholdDefinition, index: _FixtureIndex, fixtures: Fixtures
) -> None:
    """Resolve one household's records against the complete index."""
    key = definition.key
    fixtures.households.append(
        Household(
            household_id=index.resolve("household", key),
            name=definition.name,
            timezone=definition.timezone,
        )
    )
    memberships = [
        Membership.model_validate(
            _membership_fields(index, row, key), extra="forbid"
        )
        for row in definition.memberships
    ]
    fixtures.memberships.extend(memberships)
    member_ids = {membership.member_id for membership in memberships}
    fixtures.spaces.extend(
        Space.model_validate(index.fields(row, "space", key), extra="forbid")
        for row in definition.spaces
    )
    fixtures.activities.extend(
        Activity.model_validate(
            _space_fields(index, index.fields(row, "activity", key), key),
            extra="forbid",
        )
        for row in definition.activities
    )
    fixtures.calendar_entries.extend(
        CalendarEntry.model_validate(
            _require_created(
                _space_fields(index, index.fields(row, "calendar", key), key)
            ),
            extra="forbid",
        )
        for row in definition.calendar_entries
    )
    fixtures.events.extend(
        Event.model_validate(
            _event_fields(index, row, key, member_ids), extra="forbid"
        )
        for row in definition.events
    )


def load_fixtures(
    households: Sequence[Record],
    unassigned_members: Sequence[Record] = (),
) -> Fixtures:
    """Resolve fixture keys and validate all domain records.

    Args:
        households: Static household definitions.
        unassigned_members: Member definitions outside a household.

    Returns:
        A fresh set of domain objects.

    Raises:
        ValueError: If keys or references are invalid.
        ValidationError: If fields fail domain validation.

    """
    definitions = [
        HouseholdDefinition.model_validate(row) for row in households
    ]
    members = [
        *unassigned_members,
        *(row for definition in definitions for row in definition.members),
    ]
    index = _FixtureIndex()
    index.register([{"key": d.key} for d in definitions], "household")
    index.register(members, "member")
    for definition in definitions:
        for collection, namespace in _SCOPED_COLLECTIONS.items():
            index.register(
                getattr(definition, collection), namespace, definition.key
            )

    fixtures = Fixtures()
    fixtures.members.extend(
        Member.model_validate(index.fields(row, "member"), extra="forbid")
        for row in members
    )
    for definition in definitions:
        _hydrate_household(definition, index, fixtures)
    return fixtures
