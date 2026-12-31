"""Map development fixtures to versioned domain documents."""

from alder.persistence.document import Document
from alder.persistence.mapping import (
    ACTIVITY_MAPPER,
    HOUSEHOLD_MAPPER,
    MEMBER_MAPPER,
    SPACE_MAPPER,
)

from .activities import ACTIVITIES
from .households import HOUSEHOLDS
from .members import MEMBERS
from .spaces import SPACES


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
