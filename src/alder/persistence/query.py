"""Provider-independent timestamp query bounds."""

from dataclasses import dataclass
from datetime import datetime

from alder.utils import as_utc


def timestamp_key(value: datetime) -> str:
    """Encode an instant as a sortable UTC timestamp.

    Args:
        value: A timezone-aware datetime.

    Returns:
        An ISO 8601 UTC string with six fractional second digits.

    Raises:
        ValueError: If the timestamp lacks a timezone.

    """
    return (
        as_utc(value).isoformat(timespec="microseconds").replace("+00:00", "Z")
    )


@dataclass(frozen=True, slots=True)
class TimestampRange:
    """A half-open range over a top-level sortable timestamp field.

    Attributes:
        field: The name of the persisted timestamp field.
        since: Inclusive lower bound, in UTC.
        before: Exclusive upper bound, in UTC.

    Raises:
        ValueError: If the field is invalid, either bound is naive
            or the range is reversed.

    """

    field: str
    since: datetime
    before: datetime

    def __post_init__(self) -> None:
        """Validate the field and normalise the bounds.

        Raises:
            ValueError: If the field or range is invalid.

        """
        if not self.field or "." in self.field or self.field.startswith("$"):
            raise ValueError("Expected a plain top-level timestamp field")
        since = as_utc(self.since)
        before = as_utc(self.before)
        if since > before:
            raise ValueError("Time range is reversed")
        object.__setattr__(self, "since", since)
        object.__setattr__(self, "before", before)
