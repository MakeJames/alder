"""Test provider-independent timestamp query values."""

from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pytest

from alder.persistence.query import TimestampRange, timestamp_key

START = datetime(2027, 1, 1, tzinfo=UTC)


def test_timestamp_key() -> None:
    """R-BICEP: Right."""
    local = datetime.fromisoformat("2027-01-01T01:00:00.123456+01:00")
    assert timestamp_key(local) == "2027-01-01T00:00:00.123456Z"
    assert timestamp_key(START) == "2027-01-01T00:00:00.000000Z"


@pytest.mark.parametrize("field", ["", "$or", "a.b"])
def test_invalid_timestamp_field(field: str) -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValueError, match="plain top-level timestamp field"):
        TimestampRange(field, START, START)


def test_range_normalises_dst_bounds() -> None:
    """R-BICEP: Boundary."""
    zone = ZoneInfo("America/New_York")
    since = datetime(2026, 11, 1, 1, 45, tzinfo=zone, fold=0)
    before = datetime(2026, 11, 1, 1, 15, tzinfo=zone, fold=1)
    interval = TimestampRange("at", since, before)
    assert interval.since == datetime(2026, 11, 1, 5, 45, tzinfo=UTC)
    assert interval.before == datetime(2026, 11, 1, 6, 15, tzinfo=UTC)


def test_equal_timestamp_bounds() -> None:
    """R-BICEP: Boundary."""
    interval = TimestampRange("at", START, START)
    assert interval.since == interval.before == START


@pytest.mark.parametrize(
    ("since", "before"),
    [
        (START.replace(tzinfo=None), START),
        (START, START.replace(tzinfo=None)),
    ],
)
def test_naive_timestamp_bounds(since: datetime, before: datetime) -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValueError, match="Timestamp must include a timezone"):
        TimestampRange("at", since, before)


def test_reversed_timestamp_bounds() -> None:
    """R-BICEP: Error."""
    before = datetime(2026, 12, 31, 23, 59, tzinfo=UTC)
    with pytest.raises(ValueError, match="Time range is reversed"):
        TimestampRange("at", START, before)


def test_reversed_dst_bounds() -> None:
    """R-BICEP: Error."""
    zone = ZoneInfo("America/New_York")
    since = datetime(2026, 11, 1, 1, 15, tzinfo=zone, fold=1)
    before = datetime(2026, 11, 1, 1, 45, tzinfo=zone, fold=0)
    with pytest.raises(ValueError, match="Time range is reversed"):
        TimestampRange("at", since, before)
