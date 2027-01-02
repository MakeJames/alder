# Local fixtures

This directory contains one static definition per household,
with members, memberships, spaces, activities, calendar entries,
and events.
Optional home selections are separate literal definitions for presentation tests.
Members without household membership are defined separately.

Use readable, stable keys in place of document IDs.
Member keys are global;
other keys are scoped to the household and record type.
The development loader generates deterministic namespaced UUIDv5 IDs,
resolves references and validates the domain objects.
Display names can change without changing the keys.

For example, a household can define a space and activity:

```python
HOUSEHOLD = {
    "key": "example",
    "name": "Example home",
    "spaces": [{"key": "kitchen", "display_name": "Kitchen"}],
    "activities": [
        {
            "key": "reset-kitchen",
            "name": "Reset the kitchen",
            "spaces": ["kitchen"],
        },
    ],
}
```

Use `member`, `space`, `spaces`, `linked_event` and `occurrence`
for fixture references.
Event subjects use `activity:<key>` or `calendar:<key>`.
Use `member:<key>` for an event created by a member,
or the recognised actor identifier `system-fixtures` for a system event.
Home selections use `activities` and typed context `reference` keys.
Events and calendar entries require explicit creation timestamps.

Run `uv run just test` to validate the fixture definitions.
[The fixture loader](../src/alder/persistence/fixtures.py) provides
`load_fixtures(households, unassigned_members)`
to resolve and validate the supplied domain records.
Its `documents()` method maps every domain record
to a fresh document for seeding a client.

For example, seed a development document client:

```python
from alder.persistence.memory import InMemoryDocumentClient
from alder.persistence.fixtures import load_fixtures
from alder.persistence.stores import (
    HouseholdStore,
    CalendarStore,
    MembershipStore,
)
from local_data import HOUSEHOLDS, UNASSIGNED_MEMBERS

fixtures = load_fixtures(HOUSEHOLDS, UNASSIGNED_MEMBERS)
client = InMemoryDocumentClient(fixtures.documents())

households = HouseholdStore(client).list()
household_id = households[0].model.household_id
calendar = CalendarStore(client, household_id).list()
memberships = MembershipStore(client, household_id).list()
```


Explore the household visibility of a fixture member at the evaluation time:

```python
from datetime import datetime
from alder.persistence.fixtures import fixture_id
from alder.persistence.stores import MemberStore
from local_data import DATE_BASE_LINE

member_id = fixture_id("member", "lurch")
context = MemberStore(client).context(
    member_id, at=datetime.fromisoformat(DATE_BASE_LINE)
)
visible_households = context.household_ids
```

The context describes membership at the supplied time.
For web requests, resolve the member ID from a verified authentication identity
and establish household scope before reading or writing household records.
