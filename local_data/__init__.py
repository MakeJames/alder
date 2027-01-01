"""Static household definitions for tests and development."""

from .addams import HOUSEHOLD as ADDAMS
from .bathhouse import HOUSEHOLD as BATHHOUSE
from .healers import HOUSEHOLD as HEALERS
from .potts import HOUSEHOLD as POTTS
from .unassigned_members import UNASSIGNED_MEMBERS as UNASSIGNED_MEMBERS

DATE_BASE_LINE = "2027-01-01T10:30:00Z"

HOUSEHOLDS = (HEALERS, ADDAMS, POTTS, BATHHOUSE)
