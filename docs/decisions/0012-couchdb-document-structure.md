# CouchDB Document Structure

**Status:** Proposed

## Context

The document client defines a document
as an identifier, a revision and a JSON payload.
CouchDB reserves fields for its own metadata.

## Decision

Store the identifier and revision as CouchDB's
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

The CouchDB adapter translates between this representation
and the application document.

Mappers define the payload fields and schema versions.
The document client queries top-level payload fields
as described in ADRs 0007 and 0008.
The CouchDB adapter maps each query field to `data.<field>`
when constructing Mango selectors.
Both exact matches and timestamp ranges use this translation.

For example, a query on `household_id` and `effective_at`
uses `data.household_id` and `data.effective_at` in CouchDB.
Database index definitions use the same paths.

## Consequences

Application payload fields remain independent
of CouchDB metadata.
The document client contract
and domain mappers retain their existing representation.

CouchDB-specific field paths remain within the adapter
and database configuration.
