"""Static household definitions for tests and development."""

from .addams import HOME_SELECTION as ADDAMS_SELECTION
from .addams import HOUSEHOLD as ADDAMS
from .bathhouse import HOME_SELECTION as BATHHOUSE_SELECTION
from .bathhouse import HOUSEHOLD as BATHHOUSE
from .healers import HOME_SELECTION as HEALERS_SELECTION
from .healers import HOUSEHOLD as HEALERS
from .potts import HOME_SELECTION as POTTS_SELECTION
from .potts import HOUSEHOLD as POTTS
from .unassigned_members import UNASSIGNED_MEMBERS as UNASSIGNED_MEMBERS

DATE_BASE_LINE = "2027-01-01T10:30:00Z"

HOUSEHOLDS = (HEALERS, ADDAMS, POTTS, BATHHOUSE)

HOME_SELECTIONS = {
    "healers": HEALERS_SELECTION,
    "addams": ADDAMS_SELECTION,
    "potts": POTTS_SELECTION,
    "bathhouse": BATHHOUSE_SELECTION,
}
