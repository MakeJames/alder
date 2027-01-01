"""Shared domain models and utilities for the application."""

from enum import StrEnum
from typing import Annotated, ClassVar, Self

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    BeforeValidator,
    Field,
    StrictStr,
)

from alder.domain.identifier import (
    IdentifierNamespace,
    generate_identifier,
    validate_identifier,
)
from alder.utils import as_utc, empty_string_to_none, normalise_string


def _namespace(*expected: IdentifierNamespace) -> AfterValidator:
    return AfterValidator(lambda value: validate_identifier(value, *expected))


type Identifier = Annotated[StrictStr, _namespace()]
type HouseholdIdentifier = Annotated[
    StrictStr, _namespace(IdentifierNamespace.HOUSEHOLD)
]
type MemberIdentifier = Annotated[
    StrictStr, _namespace(IdentifierNamespace.MEMBER)
]
type MembershipIdentifier = Annotated[
    StrictStr, _namespace(IdentifierNamespace.MEMBERSHIP)
]
type SpaceIdentifier = Annotated[
    StrictStr, _namespace(IdentifierNamespace.SPACE)
]
type ActivityIdentifier = Annotated[
    StrictStr, _namespace(IdentifierNamespace.ACTIVITY)
]
type CalendarIdentifier = Annotated[
    StrictStr, _namespace(IdentifierNamespace.CALENDAR)
]
type EventIdentifier = Annotated[
    StrictStr, _namespace(IdentifierNamespace.EVENT)
]
type OccurrenceIdentifier = Annotated[
    StrictStr, _namespace(IdentifierNamespace.OCCURRENCE)
]
type SubjectIdentifier = Annotated[
    StrictStr,
    _namespace(IdentifierNamespace.ACTIVITY, IdentifierNamespace.CALENDAR),
]


class SystemActor(StrEnum):
    """Recognised system actors."""

    FIXTURES = "system-fixtures"


def _validate_actor(value: str) -> str:
    if value in SystemActor:
        return value
    return validate_identifier(value, IdentifierNamespace.MEMBER)


type ActorIdentifier = Annotated[StrictStr, AfterValidator(_validate_actor)]
type OptionalIdentifier[T = Identifier] = Annotated[
    T | None,
    BeforeValidator(empty_string_to_none),
]


class IdentifiedModel(BaseModel):
    """A domain model with an explicit creation boundary.

    Attributes:
        _identifier_namespace: The namespace of the model's primary identity.

    """

    _identifier_namespace: ClassVar[IdentifierNamespace]

    @classmethod
    def create(cls, **fields: object) -> Self:
        """Create a new object with a random UUID.

        Args:
            fields: The model fields apart from the primary identifier.

        Returns:
            A validated domain object with a new identifier.

        Raises:
            ValueError: If an identifier is supplied.
            ValidationError: If the supplied fields are invalid.

        """
        id_field = f"{cls._identifier_namespace}_id"
        if id_field in fields:
            raise ValueError(
                "Omit the primary identifier when creating an object"
            )
        fields[id_field] = generate_identifier(cls._identifier_namespace)
        return cls.model_validate(fields, extra="forbid")


type Markdown = Annotated[
    str,
    Field(
        min_length=1,
        max_length=10_000,
        description="A string containing Markdown-formatted text.",
    ),
]

type OptionalMarkdown = Annotated[
    Markdown | None,
    BeforeValidator(empty_string_to_none),
]

type Name = Annotated[
    str,
    Field(
        strict=True,
        min_length=1,
        max_length=255,
        description="A string containing a name.",
    ),
    BeforeValidator(normalise_string),
]


type UtcDatetime = Annotated[AwareDatetime, AfterValidator(as_utc)]
