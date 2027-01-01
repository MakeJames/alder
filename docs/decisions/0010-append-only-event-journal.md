# Append-only Event Journal

**Status:** Proposed

## Context

Household events record occurrences over time.
The evaluator uses event history to establish pressure
and its changes.
A completion, a correction and a delayed observation
all contribute new information.

## Decision

Persist one immutable document per event,
identified by its namespaced event identifier.
The event's schema version identifies its stored representation.

The journal attempts a create-only write for each event.
When the identifier already exists,
it compares the validated event fields with the recorded event.
A matching retry returns the recorded event.
Different content raises a write conflict.
Retries preserve the original identifier and creation timestamp.

Corrections have their own identifiers
and refer to earlier events through the linked event identifier.
Events may arrive out of order.
The journal validates event fields and household scope on ingestion;
the application establishes actor access and resolves references
within the household.
A linked event may arrive after its correction.

Retrieve events within one household,
optionally restricted to a subject and effective time interval.
The effective time is the occurrence timestamp
or, when absent, the creation timestamp.
Time bounds are inclusive at the start and exclusive at the end.
Sort by effective time and use event identifiers to break ties.

## Consequences

Event history remains available after its pressure decays.
The evaluator interprets corrections and pressure;
the journal retains the original records.

The document client enforces atomic creation.
If a write response is lost,
the caller can retry the same event safely.
All journal writers must use this interface;
provider permissions that prevent direct document replacement
remain a deployment concern.

The current document query contract matches household and subject.
The journal applies time bounds and sorting to those results.
Revisit provider-side range queries when event volumes warrant them.
