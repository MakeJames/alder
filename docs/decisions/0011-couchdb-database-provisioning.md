# CouchDB Database Provisioning

**Status:** Proposed

## Context

Alder uses CouchDB to store household records and events.
The database requires indexes, access controls
and validation rules before application requests can be served.

## Decision

Provision one database per Alder deployment.

An administrative process creates the database,
configures database membership
and installs version-controlled indexes and validation rules.
Provisioning is repeatable and preserves existing documents.

The web and scheduler runtimes use application credentials
with database member privileges.
Administrative credentials belong to the provisioning process.

Database validation prevents application credentials
from replacing or deleting recorded events.
Corrections are recorded as new events.

CouchDB is private to the deployment.
The application controls access to household records.

## Consequences

Database changes can be reviewed and deployed separately
from application releases.
Application credentials permit normal document operations
within the provisioned database.

Integration tests provision a disposable CouchDB instance
using the same configuration.
The CI integration job runs independently of the unit tests.
