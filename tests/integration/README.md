# CouchDB integration tests

The integration workflow starts a disposable CouchDB service.
Test fixtures create system databases, isolated test databases
and application member accounts using test-only admin credentials.
The application connection uses the member credentials.

For local development, start a disposable instance bound to loopback:

```sh
docker run --rm -p 127.0.0.1:5984:5984 \
  -e COUCHDB_USER=integration-admin \
  -e COUCHDB_PASSWORD=disposable-test-password \
  apache/couchdb:3.5.4
```

In another shell:

```sh
export ALDER_TEST_COUCHDB_DISPOSABLE=1
export ALDER_TEST_COUCHDB_URL=http://127.0.0.1:5984
export ALDER_TEST_COUCHDB_USER=integration-admin
export ALDER_TEST_COUCHDB_PASSWORD=disposable-test-password
uv run just test-integration
```

The integration tests create and remove their own database and user records.
Use a disposable instance, never a deployed database.
Unit tests and `just verify` do not contact CouchDB.

The connection currently verifies the provisioned database and account.
The suite also runs the shared direct document operation contract
and tests document structure, shared visibility and revision conflicts.
The application continues to use the memory provider
until the CouchDB query contract and runtime selection are implemented.
Use HTTPS for remote CouchDB connections;
plain HTTP is restricted to loopback.
