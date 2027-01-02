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

Set the following in the development `.env` file:

```dotenv
ALDER_DB=memory
ALDER_DB_FIXTURES=local
```

Start the web and scheduler runtimes with `uv run just dev`.
Each runtime opens its own in-memory database
and seeds the fixture documents once at startup.
Writes are local to that process and disappear on restart.

The default `ALDER_DB_FIXTURES=none` starts an empty database.
The local fixture source is available from the development checkout;
it is not included in the installed Alder wheel.

Explore the seeded records using the same persistence factory:

```python
from datetime import datetime
from alder.persistence import FixtureSource, PersistenceConfig, open_persistence
from alder.persistence.fixtures import fixture_id
from local_data import DATE_BASE_LINE

config = PersistenceConfig(fixtures=FixtureSource.LOCAL)
with open_persistence(config) as db:
    households = db.households.list()
    household_id = households[0].model.household_id
    home = db.household(household_id)
    calendar = home.calendar.list()
    memberships = home.memberships.list()

    member_id = fixture_id("member", "lurch")
    context = db.members.context(
        member_id, at=datetime.fromisoformat(DATE_BASE_LINE)
    )
    visible_households = context.household_ids
```

For web requests, resolve the member ID from a verified authentication identity
and establish household scope before reading or writing household records.
The member context describes membership at an evaluation time.
Authentication and access enforcement remain separate work.
