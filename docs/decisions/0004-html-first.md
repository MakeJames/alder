# HTML-First Application

**Status:** Accepted

## Context

Alder is intended to operate across devices
with differing capabilities,
screen sizes and interaction patterns.

Its interface should remain accessible,
responsive and maintainable.

## Decision

Alder will adopt an HTML-first approach
to application development.

HTML documents will be rendered on the server
using templates,
with CSS responsible for presentation and responsive layout.

Client-side behaviour will progressively enhance
the underlying document and its interactions.

## Rationale

Treating HTML as a document
rather than a by-product of client-side application state
provides a straightforward separation of concerns.

It reduces the amount of specialised client-side code
required to deliver the application.

## Consequences

Semantic markup and accessibility
must be considered throughout development.

JavaScript should be introduced
where it provides demonstrable value.

The server should hydrate only the information
necessary to satisfy the current request.

## Reconsideration

Reconsider particular aspects of this approach
where interaction requirements cannot be adequately met
through progressive enhancement.
