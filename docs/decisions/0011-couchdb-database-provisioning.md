# CouchDB Database Provisioning

**Status:** Proposed

## Context

Alder uses CouchDB to store household records and events.
The database requires indexes, access controls
and validation rules before application requests can be served.

## Decision

Configuration and administration of the deployed database
are maintained outside this repository.
Infrastructure manages the CouchDB service,
provisions one database per Alder deployment
and configures database membership and credentials.

Alder defines the version-controlled indexes and validation rules
required by its document schema.
The external deployment process installs those definitions
in the provisioned database.
Schema installation is repeatable and preserves existing documents.

The web and scheduler runtimes connect to the provisioned database,
check readiness
and use application credentials with database member privileges.
Administrative credentials belong to the deployment process.

Database validation prevents application credentials
from replacing or deleting recorded events.
Corrections are recorded as new events.

CouchDB is private to the deployment.
The application controls access to household records.

## Consequences

Infrastructure provisioning and schema installation
have separate lifecycles from the web and scheduler runtimes.
The runtime reports unavailable or inaccessible databases
as readiness failures.

The integration test harness provisions a disposable CouchDB database
and installs the same schema definitions used in deployments.
The CI integration job runs independently of the unit tests.
