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

An identifier will comprise a recognised namespace
and an opaque value
which together uniquely identify a domain object.

For example:

- `activity-019abc123`
- `calendar-019abc456`
- `event-019abc789`

The namespace identifies the kind of object being referenced,
allowing the application to determine
how the reference should be resolved.

Identifiers should remain stable throughout the lifetime
of the object they identify
and should not encode mutable information.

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
- Identifier generation should use consistent namespace conventions.
- Namespaces should be explicitly recognised by the application.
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
