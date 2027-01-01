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
Queries address fields within `data`.
Indexes use the corresponding payload paths.

## Consequences

Application payload fields remain independent
of CouchDB metadata.
The document client contract
and domain mappers retain their existing representation.

CouchDB-specific field paths remain within the adapter
and database configuration.
