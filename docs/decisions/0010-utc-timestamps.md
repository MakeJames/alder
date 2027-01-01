# UTC Timestamps

**Status:** Proposed

## Context

Alder records events across households in different timezones.
During a daylight saving transition,
two local timestamps can display the same time
while identifying different instants.

## Decision

Represent instants as timezone-aware UTC datetimes
within the application.
Persist timestamps as ISO 8601 strings in UTC.
Convert timezone-aware input to UTC at validation
and reject timestamps without a timezone.

Use UTC for comparisons,
ordering,
duration calculations and time-based queries.
Compare datetime values after parsing stored timestamps.
Encode indexed timestamp fields in fixed-width UTC ISO 8601 form,
including six digits of fractional seconds,
so database range comparisons follow chronological order.

Convert between UTC and local time at application boundaries
using the relevant household's IANA timezone.
When resolving local input during a daylight saving overlap,
establish which occurrence the user means.
Reject nonexistent local times during a daylight saving gap
before constructing the instant.

Calendar dates and wall times represent local civil time.
Retain those values and the household timezone
until resolving an instant is required.

## Consequences

Two timestamps representing the same instant compare equally
regardless of their original timezone.
Repeated local times remain distinct instants.

The application retains the household's timezone
for displaying events and resolving local calendar times.
