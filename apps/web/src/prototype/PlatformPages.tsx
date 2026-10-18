import { useState } from "react";
import { Link, useLocation } from "react-router";
import { resourceGroups, runFixtures } from "./data";
import { screenCatalog } from "./navigation";
import { usePrototype } from "./PrototypeContext";
import { Badge, ButtonLink, EmptyState, Facts, Icon, Notice, PageHeader, Panel, Tabs } from "./ui";

export function OrganizationPage() {
  const { pathname } = useLocation();
  const team = pathname.endsWith("/team");
  const locations = pathname.endsWith("/locations");
  return (
    <>
      <PageHeader
        eyebrow="People & access"
        title="Demo care organization"
        description="The people, places and responsibilities behind the demonstration workspace."
        action={<Badge tone="teal">Invented organization</Badge>}
      />
      <Tabs
        label="Organization sections"
        items={[
          ["/organization", "Overview"],
          ["/organization/team", "Team & roles"],
          ["/organization/locations", "Locations"],
        ]}
      />
      {!team && !locations && (
        <>
          <div className="two-columns">
            <Panel title="Organization profile">
              <div className="panel-body">
                <Facts
                  items={[
                    ["Name", "Demo care organization"],
                    ["Identifier", "SYN-ORG-001"],
                    ["Tenant", "Fixed frontend demonstration"],
                    ["Custodianship", "Illustrative only — no stored clinical record"],
                    ["Market intent", "US-first; no state selected"],
                    ["Clinical scope", "Not selected or approved"],
                  ]}
                />
              </div>
            </Panel>
            <Panel title="Care teams & relationships">
              <div className="panel-body">
                <h3>Two teams. Explicit responsibilities.</h3>
                <p className="muted">
                  Demo teams North and South illustrate care assignments. Organization membership or
                  a professional title never grants blanket chart access.
                </p>
                <div className="stacked-links">
                  <ButtonLink to="/organization/team" secondary>
                    Explore team roles
                  </ButtonLink>
                  <ButtonLink to="/governance" secondary>
                    Understand access boundaries
                  </ButtonLink>
                </div>
              </div>
            </Panel>
          </div>
        </>
      )}
      {team && (
        <Panel
          title="Team directory"
          subtitle="Fictional identities and assignments; no invitations or membership changes."
        >
          <div className="table-wrap">
            <table>
              <caption className="sr-only">Invented practitioners and roles</caption>
              <thead>
                <tr>
                  <th>Person</th>
                  <th>Role preview</th>
                  <th>Assignment</th>
                  <th>Identity status</th>
                </tr>
              </thead>
              <tbody>
                {[
                  ["Demo practitioner North", "Practitioner", "Demo team North"],
                  ["Demo practitioner South", "Practitioner", "Demo team South"],
                  ["Demo coordinator", "Organization administrator", "Operational duties only"],
                  ["Demo privacy reviewer", "Auditor", "Protected audit target, not chart editing"],
                ].map(([person, role, assignment]) => (
                  <tr key={person}>
                    <td>{person}</td>
                    <td>{role}</td>
                    <td>{assignment}</td>
                    <td>
                      <Badge tone="amber">Not verified</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
      )}
      {locations && (
        <div className="two-columns">
          {["North", "South"].map((name, index) => (
            <Panel
              key={name}
              title={`Demo location ${name}`}
              subtitle="Invented location · no real address"
            >
              <div className="panel-body">
                <span className="soft-icon">
                  <Icon name="building" size={24} />
                </span>
                <Facts
                  items={[
                    ["Location reference", `SYN-LOC-00${index + 1}`],
                    ["Room", `Room 0${index + 1}`],
                    ["Managing organization", "Demo care organization"],
                    ["Service scope", "Not selected"],
                    ["Timezone", "UTC — presentation only"],
                  ]}
                />
              </div>
            </Panel>
          ))}
        </div>
      )}
      <Notice>
        Practitioner, PractitionerRole, Organization and Location views are frontend fixtures.
        Workforce proofing, invitations, clinical roles and real assignments are not implemented
        here.
      </Notice>
    </>
  );
}

export function GovernancePage() {
  const emergency = useLocation().pathname.endsWith("/emergency");
  return (
    <>
      <PageHeader
        eyebrow="People & access"
        title={emergency ? "Emergency access" : "Access governance"}
        description={
          emergency
            ? "A separate, constrained process — never a privileged-role shortcut."
            : "Understand the layers that must agree before a real record can be accessed."
        }
      />
      <Tabs
        label="Governance sections"
        items={[
          ["/governance", "Policy & authority"],
          ["/demo/governance", "Access simulation"],
          ["/governance/emergency", "Emergency access"],
        ]}
      />
      {emergency ? (
        <>
          <Panel
            title="Break-glass is not available"
            subtitle="No emergency-access authority or eligible professional has been established."
          >
            <div className="panel-body">
              <Badge tone="amber">Deferred · cannot grant access</Badge>
              <div className="flow-steps">
                {[
                  "Verified eligibility",
                  "Purpose & narrow scope",
                  "Short-lived authority",
                  "Protected review",
                ].map((item, index) => (
                  <div key={item}>
                    <span>{index + 1}</span>
                    <h3>{item}</h3>
                    <p>Requires approved policy</p>
                  </div>
                ))}
              </div>
              <button type="button" disabled className="button button-secondary">
                Emergency access unavailable
              </button>
            </div>
          </Panel>
          <Notice>
            Neither an administrator nor a demo user can override record access. Reasons, expiry,
            notifications, review, jurisdiction rules and immutable evidence require an approved use
            case; this prototype implements none of them.
          </Notice>
        </>
      ) : (
        <>
          <div className="policy-status">
            <Icon name="shield" size={28} />
            <div>
              <h2>Normal compositions remain default-denied.</h2>
              <p>
                This UI is not an authorization system. A selected backend must independently
                authorize every request.
              </p>
            </div>
            <Badge tone="teal">No chart connection</Badge>
          </div>
          <Panel
            title="The access decision"
            subtitle="Conceptual layers from PLAN.md — not evaluated clinical policy."
          >
            <div className="table-wrap">
              <table>
                <caption className="sr-only">Required access decision layers</caption>
                <thead>
                  <tr>
                    <th>Layer</th>
                    <th>Required evidence</th>
                    <th>Prototype state</th>
                  </tr>
                </thead>
                <tbody>
                  {[
                    ["Identity", "Verified principal, fresh links and session"],
                    ["Role & relationship", "Scoped role, membership and active assignment"],
                    ["Attributes", "Tenant, subject, purpose, version and labels"],
                    ["Grant", "Explicit recipient, data, actions and expiry"],
                    ["Legal authority", "Approved jurisdiction and policy semantics"],
                    ["Integrity", "Current versions, provenance and obligations"],
                  ].map(([layer, evidence]) => (
                    <tr key={layer}>
                      <td>
                        <strong>{layer}</strong>
                      </td>
                      <td>{evidence}</td>
                      <td>
                        <Badge>Not connected</Badge>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Panel>
          <div className="two-columns">
            <Panel title="Explore sharing">
              <div className="panel-body">
                <p>
                  Walk through a fixed read-only request, acceptance, revocation and stale-version
                  conflict.
                </p>
                <ButtonLink to="/patient-portal/sharing">Open patient sharing</ButtonLink>
              </div>
            </Panel>
            <Panel title="Policy selection">
              <div className="panel-body">
                <Facts
                  items={[
                    ["Runtime registry", "No clinical policy selected"],
                    ["Foundation country packs", "Identity-only; not clinical or legal rules"],
                    ["Synthetic pack", "Simulation, not real Consent"],
                    ["Emergency override", "Unavailable"],
                  ]}
                />
              </div>
            </Panel>
          </div>
        </>
      )}
    </>
  );
}

export function ActivityPage() {
  const { state } = usePrototype();
  return (
    <>
      <PageHeader
        eyebrow="People & access"
        title="Activity & provenance"
        description="Follow your local walkthrough without confusing it with a protected audit trail."
        action={<Badge>{state.activity.length} local interactions</Badge>}
      />
      <Panel
        title="This tab’s demonstration history"
        subtitle="Only interactions performed in this tab appear below. Reloading clears them."
      >
        {state.activity.length ? (
          <ol className="timeline">
            {state.activity.map((event, index) => (
              <li key={index}>
                <span className="timeline-dot" />
                <div>
                  <strong>Local interaction {index + 1}</strong>
                  <p>{event}</p>
                </div>
              </li>
            ))}
          </ol>
        ) : (
          <EmptyState
            title="Your walkthrough starts here"
            to="/encounters/visit-a"
            label="Explore a demo encounter"
          >
            Try checking a demo item or reviewing a synthetic draft. Local interactions will appear
            here.
          </EmptyState>
        )}
      </Panel>
      <div className="two-columns">
        <Panel title="Provenance answers “where did this come from?”">
          <div className="panel-body">
            <p>
              Subject, author, source, custodian and prior versions remain visible on the invented
              patient record.
            </p>
            <ButtonLink to="/patients/demo-a/history" secondary>
              View record provenance
            </ButtonLink>
          </div>
        </Panel>
        <Panel title="Audit answers “who did what, and why?”">
          <div className="panel-body">
            <p className="muted">
              Protected audit, tamper evidence, durable deny events and patient-safe disclosures
              belong to the backend. No such claims are made for this editable browser state.
            </p>
            <ButtonLink to="/patient-portal/access-history" secondary>
              See transparency layout
            </ButtonLink>
          </div>
        </Panel>
      </div>
    </>
  );
}

export function InteroperabilityPage() {
  const [filter, setFilter] = useState("All resources");
  const groups = resourceGroups.filter(
    (group) => filter === "All resources" || group.label === filter,
  );
  return (
    <>
      <PageHeader
        eyebrow="Platform"
        title="Interoperability"
        description="Explore the intended record vocabulary and integration boundaries without contacting an API."
        action={<Badge tone="blue">FHIR R5 · 5.0.0 target</Badge>}
      />
      <Notice title="Not a conformance or support statement">
        These are the resource families in PLAN.md, not supported endpoints. The authoritative
        support matrix and clinical activation gates remain in the backend documentation.
      </Notice>
      <Panel
        title="Resource catalog"
        subtitle="The plan’s foundation, clinical, deferred and governance vocabulary."
      >
        <div className="filter-bar">
          <label className="select-field">
            Resource family
            <select value={filter} onChange={(event) => setFilter(event.target.value)}>
              <option>All resources</option>
              {resourceGroups.map((group) => (
                <option key={group.label}>{group.label}</option>
              ))}
            </select>
          </label>
          <span className="filter-count" role="status">
            {groups.reduce((count, group) => count + group.types.length, 0)} resource types
          </span>
        </div>
        <div className="resource-groups">
          {groups.map((group) => (
            <section key={group.label}>
              <div>
                <h3>{group.label}</h3>
                <p>{group.scope}</p>
              </div>
              <div className="tag-list">
                {group.types.map((type) => (
                  <code key={type}>{type}</code>
                ))}
              </div>
            </section>
          ))}
        </div>
      </Panel>
      <div className="two-columns">
        <Panel title="Clinical record boundary">
          <div className="panel-body">
            <Facts
              items={[
                ["Engine", "EHRFire — independent backend"],
                ["Persistence target", "Versioned FHIR R5 JSONB"],
                ["Validation", "Pinned approved profiles and terminology"],
                ["History and search", "Policy-bound backend interactions"],
                ["Attachments / export", "Unavailable in this prototype"],
              ]}
            />
          </div>
        </Panel>
        <Panel title="Pipeline boundary">
          <div className="panel-body">
            <Facts
              items={[
                ["Inputs", "Minimum-necessary versioned references"],
                ["Output", "Reviewed proposal, never a direct chart write"],
                ["Exchange", "Authenticated versioned APIs, not shared ORM"],
                ["Adapter", "No live external repository selected"],
                ["Bundle operations", "Not connected; no data transfer"],
              ]}
            />
          </div>
        </Panel>
      </div>
    </>
  );
}

export function OperationsPage() {
  const { state } = usePrototype();
  return (
    <>
      <PageHeader
        eyebrow="Platform"
        title="Operations"
        description="A private operations layout with illustrative state, not live service telemetry."
        action={<Badge tone="amber">Runtime unverified</Badge>}
      />
      <div className="three-columns">
        {[
          { title: "EHRFire", detail: "Clinical record boundary", icon: "layers" },
          { title: "Pipeline", detail: "Product state & review boundary", icon: "workflow" },
          { title: "Restricted worker", detail: "No HTTP or model execution", icon: "lock" },
        ].map((service) => (
          <Panel title={service.title} key={service.title}>
            <div className="panel-body">
              <span className="soft-icon">
                <Icon name={service.icon} />
              </span>
              <p>{service.detail}</p>
              <Badge>Not connected</Badge>
            </div>
          </Panel>
        ))}
      </div>
      <Panel
        title="Illustrative job inventory"
        subtitle="Reflects only the in-memory run simulator, not AsyncJob or a broker."
      >
        <div className="table-wrap">
          <table>
            <caption className="sr-only">Local synthetic job-state illustration</caption>
            <thead>
              <tr>
                <th>Reference</th>
                <th>Local state</th>
                <th>Delivery</th>
                <th>Chart promotion</th>
              </tr>
            </thead>
            <tbody>
              {runFixtures.map((fixture) => (
                <tr key={fixture.id}>
                  <td>
                    <Link to={`/pipelines/runs/${fixture.id}`}>{fixture.id}</Link>
                  </td>
                  <td>{state.runs[fixture.id]?.state}</td>
                  <td>No message sent</td>
                  <td>
                    <Badge tone="amber">Blocked</Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
      <Panel
        title="Release readiness"
        subtitle="These gates remain open; this dashboard does not run diagnostics."
      >
        <div className="readiness-list">
          {[
            "Production OIDC, workload identity and TLS",
            "Encrypted storage, restore and retained-data migration",
            "PostgreSQL and RabbitMQ isolation and recovery",
            "Selected clinical use case and policy approvals",
            "Model/provider and privacy approval",
            "Browser accessibility and human-factors acceptance",
          ].map((item) => (
            <div key={item}>
              <Icon name="lock" size={17} />
              <span>{item}</span>
              <Badge tone="amber">Open</Badge>
            </div>
          ))}
        </div>
      </Panel>
      <Notice>
        Docker execution remains deferred. No health check, deployment, backup, restore, job retry,
        publication or operational command is issued from this page.
      </Notice>
    </>
  );
}

export function SettingsPage() {
  const { state, dispatch } = usePrototype();
  const [confirmReset, setConfirmReset] = useState(false);
  return (
    <>
      <PageHeader
        eyebrow="Platform"
        title="Workspace settings"
        description="A few preferences for your walkthrough. Nothing here changes a deployment or a permission."
      />
      <div className="two-columns">
        <Panel title="Presentation" subtitle="Preferences live only in this browser tab.">
          <div className="panel-body">
            <fieldset className="preference-fieldset">
              <legend>Content density</legend>
              {(["comfortable", "compact"] as const).map((density) => (
                <label key={density} className="radio-card">
                  <input
                    type="radio"
                    name="density"
                    value={density}
                    checked={state.density === density}
                    onChange={() => dispatch({ type: "density", value: density })}
                  />
                  <span>
                    <strong>{density === "comfortable" ? "Comfortable" : "Compact"}</strong>
                    <small>
                      {density === "comfortable" ? "More space to explore" : "More rows in view"}
                    </small>
                  </span>
                </label>
              ))}
            </fieldset>
          </div>
        </Panel>
        <Panel
          title="Workspace identity"
          subtitle="Fixed, synthetic and intentionally disconnected."
        >
          <div className="panel-body">
            <Facts
              items={[
                ["Product", "HiPerCare"],
                ["Organization", "Demo care organization"],
                ["Record engine target", "EHRFire / FHIR R5 5.0.0"],
                ["Demo identity", "Unverified practitioner perspective"],
                ["Session persistence", "None — resets on reload"],
                ["Analytics / telemetry", "None in the prototype"],
              ]}
            />
          </div>
        </Panel>
      </div>
      <Panel
        title="Start a fresh walkthrough"
        subtitle="Reset the prototype’s local visits, note versions, reviews, requests, activity and density."
      >
        <div className="panel-body">
          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={confirmReset}
              onChange={(event) => setConfirmReset(event.target.checked)}
            />
            Reset only the in-memory demo state in this tab.
          </label>
          <button
            type="button"
            className="button button-danger"
            disabled={!confirmReset}
            onClick={() => {
              dispatch({ type: "reset" });
              setConfirmReset(false);
            }}
          >
            Reset prototype
          </button>
        </div>
      </Panel>
      <Notice>
        There are no credentials, real account settings or switches to enable clinical access. The
        standalone grant and pipeline simulations have their own reset controls.
      </Notice>
    </>
  );
}

export function HelpPage() {
  return (
    <>
      <PageHeader
        eyebrow="Prototype guide"
        title="Explore the whole picture."
        description="A navigable interpretation of PLAN.md, not a claim that its clinical or backend milestones are complete."
      />
      <div className="three-columns">
        {[
          {
            number: "01",
            title: "Follow an encounter",
            text: "Find a patient, explore their record and append a simulated note version.",
            to: "/patients",
          },
          {
            number: "02",
            title: "Change perspective",
            text: "Explore self-view, explicit sharing, contributions and correction requests.",
            to: "/patient-portal",
          },
          {
            number: "03",
            title: "Make a review decision",
            text: "Inspect fixed evidence and accept, edit or reject a no-model draft.",
            to: "/reviews",
          },
        ].map((item) => (
          <Panel key={item.number} title={item.title}>
            <div className="panel-body">
              <span className="large-step">{item.number}</span>
              <p>{item.text}</p>
              <ButtonLink to={item.to} secondary>
                Explore journey
              </ButtonLink>
            </div>
          </Panel>
        ))}
      </div>
      <Notice title="What this prototype does — and does not do">
        Navigation, local search, filters and demonstration state work without a backend. All
        records are invented. No authentication, clinical authority, notifications, files, exports,
        model calls, service health or production readiness are provided. State is never stored in
        browser storage and is discarded on reload.
      </Notice>
      <Panel
        title="Screen directory & plan coverage"
        subtitle={`${screenCatalog.length} concrete entry points. Patient sections also work for the other fixed demo records.`}
      >
        <div className="table-wrap">
          <table>
            <caption className="sr-only">Frontend screen coverage mapped to PLAN.md</caption>
            <thead>
              <tr>
                <th>Screen</th>
                <th>Plan reference / scope</th>
                <th>Open</th>
              </tr>
            </thead>
            <tbody>
              {screenCatalog.map((page) => (
                <tr key={page.path}>
                  <td>{page.title}</td>
                  <td>{page.plan}</td>
                  <td>
                    <Link className="text-link" to={page.path} aria-label={`Explore ${page.title}`}>
                      Explore →
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </>
  );
}

export function WelcomePage() {
  return (
    <>
      <PageHeader
        eyebrow="Welcome to HiPerCare"
        title="Care deserves a thoughtful workspace."
        description="A frontend-only prototype of connected records, transparent access and human-reviewed workflows."
      />
      <section className="welcome-panel">
        <span className="brand-mark">
          H<span>+</span>
        </span>
        <h2>Explore without signing in.</h2>
        <p>
          No identity provider is connected. There is no password form, account creation or real
          session. Enter the invented workspace or choose the patient-perspective preview.
        </p>
        <div className="action-row">
          <ButtonLink to="/">Open demo workspace</ButtonLink>
          <ButtonLink to="/patient-portal" secondary>
            Explore patient perspective
          </ButtonLink>
        </div>
      </section>
      <Notice>
        Real authentication must use the selected standards-based identity provider and backend
        session controls. Entering this prototype does not establish an identity or grant access.
      </Notice>
    </>
  );
}
