# Namespaced Identifier Resolution

**Status:** Proposed

## Context

Alder manages several types of domain object
which may be independently persisted
and referenced by other objects.

An event, for example,
might be associated with an activity, a calendar entry
or completely stand alone.
Requiring a separate property for each type of relationship
would introduce additional complexity into the domain model
as new types of object are introduced.

## Decision

Alder will adopt namespaced identifiers
for independently addressable domain objects.

An identifier comprises a recognised namespace
and a canonical UUID.
For example:

- `activity-550e8400-e29b-41d4-a716-446655440000`
- `calendar-22bfe65e-982c-42a7-9d05-e2a31ae3039a`
- `event-b32f8790-99ee-43c0-a40c-ee4ea685d526`

Generate random UUIDv4 identifiers when creating domain objects.
Development fixtures may use deterministic UUIDv5 identifiers
derived from non-personal fixture keys.
Validate the namespace and canonical UUID form when hydrating objects;
retain the supplied identifier.

The namespace identifies the kind of object being referenced,
allowing the application to determine
how the reference should be resolved.

Identifiers remain stable throughout the lifetime of the object.
Generate a new identifier only when creating a new object or occurrence.
Retain identifiers for updates and retries.

## Rationale

Namespaced identifiers allow relationships
to be expressed through a common reference property
without losing the context necessary to resolve them.

They reduce ambiguity between different types of domain object
and avoid unnecessary queries across collections of unrelated objects.

This approach supports independently addressable documents
and the selective hydration of domain objects,
while remaining independent of the underlying persistence technology.

## Consequences

- References may accommodate multiple recognised types of domain object.
- Generate and validate identifiers using shared namespace conventions.
- The application recognises the household, member, membership, space,
  activity, calendar, event and occurrence namespaces.
- System actors are distinct from member identities.
- Reference resolution should be the responsibility of the application.
- The opaque component of an identifier should not carry business meaning.
- Identifiers should remain independent of database-specific metadata.

A namespace identifies the type of object being referenced,
but does not establish its existence,
its accessibility
or the validity of the relationship.

References must still be resolved and validated
within the appropriate household and application context.

## Reconsideration

Reconsider this approach
if namespaced identifiers introduce significant complexity
in reference resolution,
interoperability or persistence.

Identifiers should provide sufficient context
to resolve an object
without becoming a representation of the object itself.
