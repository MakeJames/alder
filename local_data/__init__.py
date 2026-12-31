"""A representative fixture set for the Alder domain model."""

from .activities import ACTIVITIES
from .calendar_events import CALENDAR_ENTRIES
from .events import EVENTS
from .households import HOUSEHOLDS
from .members import MEMBERS
from .memberships import MEMBERSHIPS
from .spaces import SPACES

DATE_BASE_LINE = "2027-01-01T10:30:00Z"

FIXTURES = [
    *ACTIVITIES,
    *CALENDAR_ENTRIES,
    *EVENTS,
    *HOUSEHOLDS,
    *MEMBERS,
    *MEMBERSHIPS,
    *SPACES,
]
