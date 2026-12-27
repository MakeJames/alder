# Document-Oriented Persistence

**Status:** Investigation

## Context

Alder will manage several forms of information
with different lifecycles and access patterns.

These include household configuration,
activities, observations, events
and representations of current household state.

The structure and relationships of this information
are likely to evolve as the application develops.

## Decision

Document-oriented persistence will be investigated
as the initial approach to data storage.

Consider independently addressable documents,
explicit relationships between records
and hydration of application objects from relevant subsets of data.

## Rationale

Document-oriented storage may provide useful flexibility
when representing information with differing structures,
lifecycles and update patterns.

It may also allow the application to retrieve
only the information relevant to a particular workload.

## Investigation

Experiments should evaluate:

- Document boundaries and relationships.
- Concurrent updates and consistency.
- Query patterns and hydration costs.
- Historical records and derived state.
- Data validation and schema evolution.
- Backup, restoration and recovery.

Persistence technology should be accessed
through explicit application interfaces
where doing so provides a meaningful separation of concerns.

## Reconsideration

A database implementation will be selected
following practical investigation.

This decision does not exclude relational persistence
where it offers a more appropriate solution.
