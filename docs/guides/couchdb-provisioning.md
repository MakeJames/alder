# Provisioning CouchDB

Alder uses a shared database for its web and scheduler runtimes.
Provision one database per Alder deployment,
with separate credentials for each runtime.

Database installation, configuration and administration are the responsibility
of the infrastructure operator.
See [ADR 0011](../decisions/0011-couchdb-database-provisioning.md).

## Prepare the server

Follow the Apache CouchDB
[installation instructions](https://docs.couchdb.org/en/stable/install/index.html)
and [single node setup](https://docs.couchdb.org/en/stable/setup/single-node.html).
Create a server administrator and complete the single node setup in Fauxton
using the local `/_utils#setup` page,
or configure `[couchdb] single_node = true` in CouchDB's local configuration.
Confirm that the setup created the system databases,
including `_users`.

Keep CouchDB on a private network.
For example,
bind to loopback when a TLS reverse proxy runs on the same host,
and restrict proxy access to the application and administrators.
Use a TLS certificate signed by a certificate authority trusted by the client.
Alder requires HTTPS for non-loopback connections and verifies certificates.
Keep certificate verification enabled.

Secure the server's configuration and data directories.
Arrange backups and test restoration before storing household data.
See the CouchDB [HTTP configuration](https://docs.couchdb.org/en/stable/config/http.html)
and [authentication configuration](https://docs.couchdb.org/en/stable/config/auth.html)
references.

## Create the database and accounts

The following examples use Bash, curl and jq in an interactive terminal.
Run them as an administrator against a newly provisioned server,
or adapt the names for an existing server.
These shell variables are examples,
not Alder application settings.

```bash
COUCH_URL=https://couchdb.example.invalid
COUCH_ADMIN=deployment-admin
COUCH_DB=alder
WEB_USER=alder-web
SCHEDULER_USER=alder-scheduler
```

Use distinct database and account names for each deployment.
Use lowercase letters, digits and hyphens in the example names.
For local administration on the CouchDB host,
`http://127.0.0.1:5984` is also acceptable.
Curl prompts for the administrator's password on the terminal,
leaving standard input available for JSON request bodies.
For unattended provisioning,
supply credentials through a protected curl configuration file
managed by the deployment environment.

Create the database:

```bash
curl --fail --silent --show-error --user "$COUCH_ADMIN" \
  --request PUT "$COUCH_URL/$COUCH_DB"
```

A successful creation returns HTTP 201 and an `ok` response.
If CouchDB returns HTTP 412, the database already exists;
inspect it and retain its documents.

Create two [CouchDB user documents](https://docs.couchdb.org/en/stable/intro/security.html#creating-a-new-user).
Generate a distinct password for each account and store it securely.
The following function passes the new password through standard input
rather than including it in the URL or command arguments.
Run it with shell tracing disabled.

```bash
set +x
set -o pipefail

create_member() {
  local username="$1" password
  read -rsp "New password for ${username}: " password || return
  printf '\n'
  [ -n "$password" ] || return 1
  printf '%s' "$password" |
    jq -Rs --arg name "$username" \
      '{name: $name, password: ., roles: [], type: "user"}' |
    curl --fail --silent --show-error --user "$COUCH_ADMIN" \
      --request PUT --header 'Content-Type: application/json' \
      --data-binary @- "$COUCH_URL/_users/org.couchdb.user:$username"
}

create_member "$WEB_USER" && create_member "$SCHEDULER_USER"
```

Give both accounts explicit membership of the database.
The [security object](https://docs.couchdb.org/en/stable/api/database/security.html)
controls database access.
Members can read and write application documents;
administrators can also manage design documents and database permissions.

The following request replaces the whole security object.
On an existing database,
review its current permissions before making changes.

```bash
jq -n --arg web "$WEB_USER" --arg scheduler "$SCHEDULER_USER" \
  '{admins: {names: [], roles: []},
    members: {names: [$web, $scheduler], roles: []}}' |
  curl --fail --silent --show-error --user "$COUCH_ADMIN" \
    --request PUT --header 'Content-Type: application/json' \
    --data-binary @- "$COUCH_URL/$COUCH_DB/_security"
```

The explicit list restricts access to these members and server administrators.
Keep the member list populated;
an empty member list and role list allow unrestricted database access.

## Install the application schema

Install or upgrade Alder's indexes and document validation rules
during deployment, before starting either runtime.
Use the version-controlled definitions for the version of Alder being deployed.
See [ADR 0012](../decisions/0012-couchdb-document-structure.md)
for the document structure and index field paths.

Run schema installation with deployment-only administrative credentials.
Reapply definitions without deleting existing application documents.
The schema installer is under development.

Supply the server URL, database name and each runtime's own member credentials
through deployment configuration.
Keep credentials outside version control.
The runtime secrets must contain only the corresponding member credentials;
keep administrative credentials separate.

The CouchDB connection and readiness checks are implemented.
The application still uses the memory provider until CouchDB document operations
and runtime integration are complete.

## Verify access

Repeat these checks for both accounts,
using their passwords rather than the administrator's.
Database members can read the security object with `GET`;
changing it with `PUT` requires administrative access.

```bash
for account in "$WEB_USER" "$SCHEDULER_USER"; do
  curl --fail --silent --show-error --user "$account" \
    "$COUCH_URL/_session" | jq '.userCtx'
  curl --fail --silent --show-error --user "$account" \
    "$COUCH_URL/$COUCH_DB" | jq '.db_name'
  curl --fail --silent --show-error --user "$account" \
    "$COUCH_URL/$COUCH_DB/_security" | jq .
done
```

Confirm that:

- The session name matches the account and its roles omit `_admin`.
- The returned database name matches the provisioned database.
- The security object lists the account under `members.names`,
  with neither the account nor its roles under `admins`.

Check that access without credentials fails:

```bash
curl --silent --show-error --output /dev/null --write-out '%{http_code}\n' \
  "$COUCH_URL/$COUCH_DB"
```

Expect HTTP 401 or 403.
Check that neither runtime has access to other deployment databases.
A successful server health check alone does not establish database readiness.

The application connection checks the authenticated identity,
target database and explicit permissions.
It rejects unavailable databases, server administrators,
database administrators and accounts without explicit membership by name or role.

## Development and CI

The [integration test guide](../../tests/integration/README.md)
describes a disposable CouchDB instance and test-only credentials.
The test harness creates and removes its own databases and accounts.
Use a separate disposable instance for these tests,
never the deployed database.
