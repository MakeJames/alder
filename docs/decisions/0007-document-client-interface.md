# Injectable Document Client

**Status:** Proposed

## Context

Alder's web and scheduler runtimes
need to retrieve relevant subsets of independently addressable documents.
The application should be able to operate against representative fixtures
or a persistent document store
without changing its domain objects or application services.

## Decision

Use a synchronous structural protocol,
`alder.persistence.client.DocumentClient`,
injected into application stores.

A document comprises a stable identifier,
a JSON object containing the application payload,
and an optional opaque revision.
Domain mapping, including document types and schema versions,
is a separate responsibility (#15).
The client does not interpret identifiers or household relationships.

| Operation | Result |
| --- | --- |
| `check(id)` | Boolean existence check |
| `get(id)` | Document with its current revision |
| `fetch(ids)` | Documents in input order, including repeated identifiers |
| `query(match)` | Unordered list of documents matching all supplied fields |
| `put(document)` | Stored document with its new revision |

A missing individual or bulk document raises `DocumentNotFoundError`.
Bulk reads return no partial list;
an empty request returns an empty list.
Checks return false for absent documents,
not for failures communicating with the provider.

Queries match a non-empty mapping of top-level string fields exactly.
This is sufficient for initial document-type and household lookups.
It is not a general query language.
Range queries, sorting and explicit pagination
should be considered against actual retrieval needs.
No results is an empty list;
the order of query results is not part of the contract.

The client returns independent document snapshots
and must not retain mutable references to caller-owned payloads.

## Concurrency

A document with no revision represents a create-only operation.
A document with a revision represents a conditional full replacement.

The provider must atomically enforce these preconditions.
Duplicate creates,
stale revisions and attempted updates of absent documents
raise `DocumentConflictError`.
Every successful write returns the new opaque revision;
the client does not modify the submitted document.

A failed transport operation raises `DocumentTransportError`.
It is not evidence that a write did not take place;
callers should inspect the current document before retrying.

For example:

```python
from dataclasses import replace

from alder.persistence.document import Document

created = client.put(Document("activity-123", {"name": "Reset kitchen"}))
updated = client.put(replace(created, data={"name": "Reset the kitchen"}))
```

Event immutability and idempotent journal ingestion
are store-level requirements (#16),
not generic document client behaviour.

## Provider-specific capabilities

A CouchDB adapter translates identifiers and revisions
to and from its own metadata.
The application must not inspect or manufacture revision tokens.

Bulk reads and exact-match queries
are implemented using the provider's retrieval mechanisms.
Any paging needed to fulfil the common contract is an adapter detail.
CouchDB-specific indexes, Mango selectors, changes feeds,
replication and conflict resolution remain outside this interface.
A query is not an authorisation boundary;
stores and application services must enforce household access.

Client connection settings, lifecycles, failure translation
and database readiness belong to the individual adapters.

## Contract tests

`tests.persistence.contract.DocumentClientContract`
defines the shared observable behaviours.
Each implementation provides a function-scoped `client` fixture
which returns a fresh, empty store,
and inherits the contract in its test suite.

```python
class TestMemoryDocumentClient(DocumentClientContract):
    pass
```

The in-memory implementation (#13) and CouchDB implementation (#14)
will run these same tests.
Provider-specific transport failure and lifecycle tests
remain the adapter's responsibility.

## Reconsideration

Extend the contract where application retrieval requirements demonstrate a need.
Do not introduce generic query builders,
an asynchronous interface or provider-specific operations
until a workload requires them.
