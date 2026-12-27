# Configurable Monolith

**Status:** Accepted

## Context

Alder has workloads with different operational characteristics.

The web application responds to user interaction,
while background evaluation considers household state,
historical activity and changing priorities.

These workloads need not share the same process lifecycle.

## Decision

Alder will adopt a configurable modular monolith.

The application will be developed,
versioned and distributed as a single package
with independently executable runtimes.

Initially these are:

- Web application.
- Background scheduler.

Deployments may operate either runtime independently,
or both together.

Shared domain models and application functionality
will remain within the same package.

## Rationale

This provides separation of operational concerns
without introducing the complexity of independently versioned services,
service discovery
or network-based communication between application components.

## Consequences

Runtime boundaries must be explicit.

Each runtime should be independently testable,
configurable and observable.

Shared functionality should not depend upon a particular runtime.

## Reconsideration

Reconsider this architecture if independent scaling,
release cycles, security boundaries
or operational requirements justify further separation.
