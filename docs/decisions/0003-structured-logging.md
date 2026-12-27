# Structured Logging

**Status:** Accepted

## Context

Alder operates multiple runtimes
with different responsibilities.

Understanding application behaviour requires visibility
of both individual operations and their surrounding context.

Unstructured logging makes this information
difficult to correlate and interpret.

## Decision

Alder will use [structlog](https://www.structlog.org/en/stable/)
as its primary application logging framework.

Application and standard-library logging
will share a consistent output configuration.

## Rationale

Structured logging allows contextual information
to be associated with application events
without embedding that information in message strings.

## Consequences

Logging configuration will be shared across runtimes.

Logs should describe meaningful application events
and avoid unnecessary noise or disclosure of sensitive information.

Formatting and presentation should remain separate
from the application events themselves.

## Reconsideration

Reconsider the logging framework
if it materially limits application visibility,
integration or maintainability.
