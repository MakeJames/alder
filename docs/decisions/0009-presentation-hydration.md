# Presentation Hydration

**Status:** Proposed

## Context

The home view presents a household message,
a selection of activities
and relevant context.
The document stores maintain independent domain records.

## Decision

Presentation models describe the information a view needs.
They contain display values and stable identifiers.

The application selects relevant records
and supplies their identifiers to a hydrator.
The hydrator uses domain stores
to retrieve the selected records
and resolve their required references through bulk reads.

Templates receive the hydrated presentation models.
Data fetching and relevance decisions belong to the application.

An empty selection represents a valid view.
Missing records, invalid data and provider failures remain distinct errors
for the request handler to handle.

## Consequences

Fixture selections can exercise read models before the evaluator exists.
The evaluator will supply relevant activities, messages and context
as its capabilities develop.
The hydration boundary can later consume materialised projections
without changing the templates.
