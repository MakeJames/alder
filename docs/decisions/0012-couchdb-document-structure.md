# CouchDB Document Structure

**Status:** Proposed

## Context

Alder's domain model defines a number of bounded contexts,
each with ids, constraints and relationships.

The documents preserved in CouchDB are application documents.
We want to preserve the application document structure
and avoid introducing CouchDB-specific fields into the application domain.
Equally,
we need to avoid creating a conflict between CouchDB's reserved fields
and the application document fields.

The existing document client defines a document
as an identifier,
a revision
and a JSON payload.

## Decision

Store the domain identifier
and revision as CouchDB's
`_id` and `_rev` fields.
Store the document payload under `data`.

```json
{
  "_id": "household-1",
  "_rev": "1-example",
  "data": {
    "type": "household",
    "schema_version": 1,
    "name": "Home"
  }
}
```

Application code can map this representation
to the existing application document structure.

Mappers define the payload fields and schema versions.
The document client queries top-level payload fields
as described in ADRs 0007 and 0008.
The CouchDB adapter maps each query field to `data.<field>`
when constructing Mango selectors.
Both exact matches and timestamp ranges use this translation.

For example,
an event query on `household_id` and `effective_at`
uses `data.household_id` and `data.effective_at` in CouchDB.

This structure allows the application to evolve its document structure
without impacting the CouchDB adapter or database configuration.

## Consequences

Application payload fields remain independent
of CouchDB metadata.

The document client contract
and domain mappers retain their existing representation.

CouchDB-specific field paths remain within the adapter
and database configuration.
