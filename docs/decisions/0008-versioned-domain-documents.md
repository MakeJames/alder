# Versioned Domain Documents

**Status:** Proposed

## Context

Alder's domain models and stored documents
have different responsibilities.
Stores translate between them
and retrieve the records needed for a workload.

## Decision

Persist each independently addressable domain object
as a document with its namespaced identifier in the document envelope.

The payload contains the document type,
schema version
and domain fields.
Relationship identifiers remain top-level fields of the payload
where the application queries them.

For example,
an activity document contains:

- Type: `activity`.
- Schema version: `1`.
- Its household identifier and space identifiers.
- Its activity fields.

The document format determines the schema version.
Mappers validate the identifier, type and supported version
before constructing a domain model.
When the document format evolves,
the mapper translates supported historical versions.
An unsupported version raises a mapping error.

Stores return domain models with separate revision metadata
so that callers can request conditional writes.
The application establishes the actor's household access.
Space and activity stores operate within that household,
validate references on writes
and constrain reads and replacements to the household.

Related objects remain independently addressable.
Callers retrieve them by identifier or query as needed.

## Consequences

Development fixtures use the same domain mapping as the stores,
and both document clients can use the same store tests.
Event history and its immutability rules are addressed in #16.
