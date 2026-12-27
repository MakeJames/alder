# Semantic Document Authoring

**Status:** Accepted

## Context

Alder makes extensive use of HTML documents,
templates and Markdown documentation.

These documents are maintained by humans
as well as interpreted by software.

Their source should be as understandable
as their rendered representation.

## Decision

Alder will adopt semantic document authoring conventions.

Documents should communicate their meaning and structure
through their markup,
rather than relying upon presentation alone.

Where whitespace permits,
prose should follow [Semantic Line Breaks](https://sembr.org/),
with lines broken at meaningful linguistic boundaries
rather than arbitrary character limits.

HTML should favour semantic elements,
meaningful document hierarchies
and native browser functionality.

Markdown should favour standard syntax
and remain readable without rendering.

## Rationale

Semantic line breaks make documents easier to read,
review and modify within source control.

Semantic markup communicates intent
to browsers, assistive technologies
and developers maintaining the application.

Together, these conventions support accessibility,
maintainability and a separation between
content, structure, presentation and behaviour.

## Consequences

- Prose should wrap at sentence, clause or phrase boundaries.
- Document hierarchies should reflect meaning rather than appearance.
- Native HTML elements should be preferred over generic containers.
- Presentation should remain the responsibility of CSS.
- Markup should avoid unnecessary nesting and abstraction.
- Automated formatting should preserve meaningful document structure.

These conventions should not be applied
where whitespace carries functional significance
or where doing so would alter document behaviour.

## Reconsideration

Reconsider individual conventions
where they conflict with accessibility,
correctness or established language tooling.

The objective is readable, meaningful documents,
not mechanical adherence to formatting rules.

## In Practice

Rather than formatting prose according to an arbitrary column width:

```markdown
Alder helps the household manage its cleaning activities by
considering its current condition, historical observations and
available capacity.
```

We would prefer:

```markdown
Alder helps the household manage its cleaning activities
by considering its current condition,
historical observations
and available capacity.
```

Rather than constructing HTML with generic containers:

```html
<div class="section">
    <div class="heading">Household activities</div>
    <div class="action" onclick="complete()">
        Complete
    </div>
</div>
```

We would favour markup that expresses its own meaning:

```html
<section aria-labelledby="activities-heading">
    <h2 id="activities-heading">
        Household activities
    </h2>
    <button type="submit">Complete</button>
</section>
```
