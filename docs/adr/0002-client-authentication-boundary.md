# ADR 0002: Standards-based identity and client-specific sessions

- Status: accepted boundary; provider selection pending
- Date: 2026-08-18

## Decision

Use a standards-based OpenID Connect provider. The browser will use a server-managed session in a
Secure, HttpOnly, SameSite cookie with Django CSRF protection. The native app will use Authorization
Code with PKCE in the system browser and OS-backed credential storage.

## Consequences

- No client stores tokens, session identifiers, or PHI in browser storage or React state intended
  for persistence.
- The local Keycloak service only enables integration development. It does not select the
  production provider.
- Identity mapping uses issuer and subject; application authorization still evaluates membership,
  relationship, purpose, resource, and field.
- Identity login endpoints remain unimplemented until provider, tenant, recovery, MFA, and
  break-glass policies are approved.
