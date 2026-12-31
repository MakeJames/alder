"""Convert static development fixtures to application objects."""

from pydantic import TypeAdapter

from alder.persistence.document import Document
from alder.persistence.mapping import (
    ACTIVITY_MAPPER,
    HOUSEHOLD_MAPPER,
    MEMBER_MAPPER,
    SPACE_MAPPER,
)
from alder.presentation.models import HomeSelection
from local_data import ACTIVITIES, HOUSEHOLDS, MEMBERS, SPACES
from local_data.presentation import HOME_SELECTIONS

HOME_SELECTIONS_ADAPTER: TypeAdapter[tuple[HomeSelection, ...]] = TypeAdapter(
    tuple[HomeSelection, ...]
)


def domain_documents() -> list[Document]:
    """Map household, member, space and activity fixtures.

    Returns:
        New documents suitable for seeding either document client.

    Raises:
        ValidationError: If fixture fields fail domain validation.
        DocumentMappingError: If a fixture cannot be represented as a document.

    """
    return [
        *[
            HOUSEHOLD_MAPPER.to_document(
                HOUSEHOLD_MAPPER.model_type.model_validate(row, extra="forbid")
            )
            for row in HOUSEHOLDS
        ],
        *[
            MEMBER_MAPPER.to_document(
                MEMBER_MAPPER.model_type.model_validate(row, extra="forbid")
            )
            for row in MEMBERS
        ],
        *[
            SPACE_MAPPER.to_document(
                SPACE_MAPPER.model_type.model_validate(row, extra="forbid")
            )
            for row in SPACES
        ],
        *[
            ACTIVITY_MAPPER.to_document(
                ACTIVITY_MAPPER.model_type.model_validate(row, extra="forbid")
            )
            for row in ACTIVITIES
        ],
    ]


def home_selections() -> tuple[HomeSelection, ...]:
    """Validate the static home selection fixtures.

    Returns:
        Typed selections for the presentation hydrator.

    Raises:
        ValidationError: If a selection contains invalid fields.

    """
    return HOME_SELECTIONS_ADAPTER.validate_python(
        HOME_SELECTIONS, extra="forbid"
    )
