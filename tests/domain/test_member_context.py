"""Test membership-derived household visibility."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from alder.domain.membership import MemberContext, Membership, MembershipEvent
from tests.identifiers import sample_id

MEMBER = sample_id("member-1")
OTHER_MEMBER = sample_id("member-2")
HOME = sample_id("household-1")
OTHER_HOME = sample_id("household-2")
BASELINE = datetime(2027, 1, 1, tzinfo=UTC)


def membership(
    event: MembershipEvent = MembershipEvent.JOINED,
    *,
    household: str = HOME,
    member: str = MEMBER,
    at: datetime = BASELINE,
) -> Membership:
    """Create an immutable membership event."""
    return Membership.create(
        household_id=household,
        member_id=member,
        membership_event=event,
        event_date=at,
    )


def test_empty_memberships() -> None:
    """R-BICEP: Boundary."""
    assert MemberContext.from_memberships(
        MEMBER, [], at=BASELINE
    ) == MemberContext(
        member_id=MEMBER,
        household_ids=frozenset(),
        as_of=BASELINE,
    )


def test_multiple_households() -> None:
    """R-BICEP: Right."""
    events = [membership(), membership(household=OTHER_HOME)]
    assert MemberContext.from_memberships(
        MEMBER, events, at=BASELINE
    ).household_ids == {HOME, OTHER_HOME}


@pytest.mark.parametrize(
    ("events", "expected"),
    [
        ([membership()], {HOME}),
        ([membership(MembershipEvent.LEFT)], set()),
        (
            [
                membership(),
                membership(
                    MembershipEvent.LEFT, at=BASELINE + timedelta(hours=1)
                ),
            ],
            set(),
        ),
        (
            [
                membership(),
                membership(
                    MembershipEvent.LEFT, at=BASELINE + timedelta(hours=1)
                ),
                membership(at=BASELINE + timedelta(hours=2)),
            ],
            {HOME},
        ),
        (
            [
                membership(),
                membership(
                    MembershipEvent.LEFT, at=BASELINE + timedelta(hours=1)
                ),
                membership(household=OTHER_HOME),
            ],
            {OTHER_HOME},
        ),
    ],
)
def test_latest_membership_event(
    events: list[Membership], expected: set[str]
) -> None:
    """R-BICEP: Right."""
    at = BASELINE + timedelta(days=1)
    assert (
        MemberContext.from_memberships(
            MEMBER, reversed(events), at=at
        ).household_ids
        == expected
    )


@pytest.mark.parametrize(
    ("evaluation", "expected"),
    [
        (BASELINE - timedelta(microseconds=1), set()),
        (BASELINE, {HOME}),
        (BASELINE + timedelta(hours=1) - timedelta(microseconds=1), {HOME}),
        (BASELINE + timedelta(hours=1), set()),
    ],
)
def test_membership_evaluation_boundary(
    evaluation: datetime, expected: set[str]
) -> None:
    """R-BICEP: Boundary."""
    events = [
        membership(),
        membership(MembershipEvent.LEFT, at=BASELINE + timedelta(hours=1)),
    ]
    assert (
        MemberContext.from_memberships(
            MEMBER, events, at=evaluation
        ).household_ids
        == expected
    )


@pytest.mark.parametrize(
    "events",
    [
        [membership(), membership(MembershipEvent.LEFT)],
        [membership(MembershipEvent.LEFT), membership()],
    ],
)
def test_conflicting_events_at_same_instant(events: list[Membership]) -> None:
    """R-BICEP: Boundary."""
    assert not MemberContext.from_memberships(
        MEMBER, events, at=BASELINE
    ).household_ids


def test_conflict_can_be_superseded() -> None:
    """R-BICEP: Right."""
    events = [
        membership(),
        membership(MembershipEvent.LEFT),
        membership(at=BASELINE + timedelta(hours=1)),
    ]
    assert MemberContext.from_memberships(
        MEMBER, events, at=BASELINE + timedelta(hours=1)
    ).household_ids == {HOME}


def test_evaluation_normalises_timezone() -> None:
    """R-BICEP: Cross-check."""
    local = BASELINE.astimezone(timezone(timedelta(hours=9)))
    context = MemberContext.from_memberships(MEMBER, [membership()], at=local)
    assert context.as_of == BASELINE
    assert context.as_of.tzinfo is UTC
    assert context.household_ids == {HOME}


def test_other_member_rejected() -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValueError, match="another member"):
        MemberContext.from_memberships(
            MEMBER, [membership(member=OTHER_MEMBER)], at=BASELINE
        )


def test_invalid_member_identifier() -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValueError, match="namespace"):
        MemberContext.from_memberships(HOME, [], at=BASELINE)


def test_naive_evaluation_time() -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValueError, match="timezone"):
        MemberContext.from_memberships(
            MEMBER, [], at=BASELINE.replace(tzinfo=None)
        )
