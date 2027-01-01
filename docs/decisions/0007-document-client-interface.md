# Injectable Document Client

**Status:** Proposed

## Context

Alder's web and scheduler runtimes
retrieve different subsets of household documents.
Application stores need a common interface
for both fixture-backed development and persistent storage.

## Decision

Introduce a synchronous `DocumentClient` protocol,
injected into application stores.

Each document comprises a stable identifier,
a JSON payload and an optional opaque revision.

| Operation | Result |
| --- | --- |
| `check(id)` | Whether the document exists |
| `get(id)` | Document with its current revision |
| `fetch(ids)` | Documents in input order, including repeated identifiers |
| `query(match, interval=None)` | Documents matching the supplied fields and timestamp interval |
| `put(document)` | Stored document with its new revision |

Queries match one or more plain, top-level fields
against exact, case-sensitive string values.
An optional timestamp interval restricts matches to a top-level UTC timestamp,
inclusive at the start and exclusive at the end.
Adapters apply the interval before returning documents.
Results are unordered.
An empty bulk request or a query with zero matches
returns an empty list.

A missing document raises `DocumentNotFoundError`
when retrieved through `get` or `fetch`.
Bulk retrieval raises on the first missing identifier
in request order.
Existence checks return false for absent documents.

## Concurrency

A write without a revision creates a new document.
A write with the current revision replaces its complete payload.

The provider enforces these preconditions atomically.
Duplicate creates, stale revisions and updates to absent documents
raise `DocumentConflictError`.

Successful writes return a new revision.
Clients return independent snapshots
and preserve the submitted document.

Provider communication failures raise `DocumentTransportError`.
Following a failed write,
inspect the current document before retrying.

## Responsibilities

Application stores map documents to domain objects (#15).
Stores and application services resolve references
and enforce household access.
The event journal enforces immutability
and idempotent ingestion (#16).

Adapters translate provider identifiers and revisions
and manage connections, lifecycle and readiness.
Applications treat revision tokens as opaque values.

CouchDB indexes, Mango selectors, changes feeds,
replication and conflict resolution
belong to the provider integration.

## Contract testing

Each adapter inherits
`tests.persistence.contract.DocumentClientContract`
and supplies a function-scoped `client` fixture
with a fresh, empty store.

The in-memory (#13) and CouchDB (#14) clients
run the same contract tests.
Adapter-specific tests cover transport failures
and connection lifecycle.

## Reconsideration

Extend the interface when a store requires ordering
or explicit pagination.
Introduce asynchronous operations
when a runtime requires them.
