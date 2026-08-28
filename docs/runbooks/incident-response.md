# Incident response outline

- Establish incident command, clinical safety ownership, privacy ownership, and a sanitized
  communications channel.
- Contain by revoking sessions and workload identities, disabling affected integrations or model
  use cases, restricting egress, and preserving evidence.
- Never copy PHI into tickets, chat, routine logs, or hosted CI artifacts.
- Determine affected tenants, data classes, jurisdictions, time window, and safety impact from the
  approved audit source.
- Follow jurisdiction-specific breach, patient-safety, vendor, and regulator notification rules.
- Recover from verified images and isolated backups; validate authorization and audit before
  reopening traffic.
- Record causes, control failures, corrective actions, owners, deadlines, and evidence without
  embedding clinical content.
