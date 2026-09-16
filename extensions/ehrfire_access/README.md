# ehrfire-access

Independently packaged, default-denied synthetic governance foundation. Immutable
facts, exact-version read policy, grant lifecycle and revocation checks support
explicit development/test evaluation only. No clinical policy is enabled.
Intended public, but license and release approval remain deferred.
Django app/migration identity is owned here. No frontend, Pipeline database, or chart-model copies.

See [scope, trusted interfaces and limitations](docs/synthetic-governance.md).
After resolving the declared workspace:

```bash
uv run --package ehrfire-access --group test pytest \
  -c extensions/ehrfire_access/pyproject.toml extensions/ehrfire_access/tests
```

No public grant/identity endpoint or verifier is shipped. PostgreSQL acceptance
requires a disposable PostgreSQL database, not SQLite diagnostics.

## Local release preparation

See [ownership, security/support and release gates](RELEASE.md) and the
[unreleased changelog](CHANGELOG.md). The private monorepo remains canonical;
no publication, external repository or public support promise is enabled.
