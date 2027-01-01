# Local fixtures

This directory contains one static definition per household,
with members, memberships, spaces, activities, calendar entries,
events and an optional home selection.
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
[The fixture loader](../scripts/fixture_loader.py) provides `load_fixtures()`
to produce all domain models and home selections.
Its `documents()` method maps the models supported by the existing stores
to fresh documents for seeding a client.
Membership and calendar documents can be added when their stores exist.

For example, hydrate a home view against the committed fixtures:

```python
from alder.persistence.memory import InMemoryDocumentClient
from alder.presentation.hydration import hydrate_home
from scripts.fixture_loader import domain_documents, home_selections

client = InMemoryDocumentClient(domain_documents())
view = hydrate_home(client, home_selections()[0])
```
