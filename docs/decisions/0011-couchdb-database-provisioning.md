# CouchDB Database Provisioning

**Status:** Proposed

## Context

Initially, Alder will use CouchDB to store household records and events.
The database requires indexes, access controls
and validation rules before application requests can be served.

Web and scheduler runtimes connect to the same provisioned database.

Automated, repeatable deployments of the application
require a defined process for installing and upgrading the database schema.

This decision relates to the provision
and account management of an Alder runtime using CouchDB as its database.

## Decision

Configuration and administration of the deployed database
are maintained outside this repository.
The indexes and validation rules required by its document schema
are defined in version-controlled application code.

Additional CouchDB administration is required to provision
a database,
and create credentials with appropriate privileges for the web
and scheduler runtimes.

As part of the deployment process,
the index and document schema definitions are installed.
This may require temporary administrative credentials.
These should be provided as
runtime environment variables to the deployment process.
Schema installation is repeatable and preserves existing documents.

The recommended approach is to:
1. Provision a CouchDB database for the deployment.
2. Create a database user account for the web runtime.
3. Create a database user account for the scheduler runtime.
4. Provide the database connection information
and application credentials to the deployment configuration.

These steps are a prerequisite to a deploy the web and scheduler runtimes.

Database Administrative privileges **must**
be restricted to the deployment process.
Application runtime database credentials
must be scoped to the provisioned database and
must only have database member privileges.

The application manages database connection lifecycles and readiness checks
and uses application credentials with database member privileges.

Administrative access credentials only belong to the deployment process.
They are not used by the web or scheduler runtimes.

## Consequences

Application deployment depends on CouchDB administration by a privileged user,
outside the application code repository.

Infrastructure provisioning and schema installation
have separate lifecycles from the web and scheduler runtimes.

The runtime reports unavailable or inaccessible databases
as readiness failures.

A CI integration job is required to verify that
a CouchDB database can be provisioned and the schema installed successfully.
This will run independently of the unit tests.
