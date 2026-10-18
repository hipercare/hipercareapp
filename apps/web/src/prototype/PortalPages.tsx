import { useState } from "react";
import { Link, useLocation } from "react-router";
import { GovernanceDemo } from "../GovernanceDemo";
import { portalTabs } from "./navigation";
import { usePrototype } from "./PrototypeContext";
import { Badge, ButtonLink, Facts, Notice, PageHeader, Panel, Tabs } from "./ui";

function RequestPreview({ kind }: { kind: "contribution" | "amendment" }) {
  const { state, dispatch } = usePrototype();
  const [confirmed, setConfirmed] = useState(false);
  const amendment = kind === "amendment";
  return (
    <div className="two-columns">
      <Panel
        title={amendment ? "Request a correction" : "Add patient-generated information"}
        subtitle="A fixed example, without personal or medical text entry."
      >
        <form
          className="panel-body"
          onSubmit={(event) => {
            event.preventDefault();
            if (confirmed) dispatch({ type: "request", kind });
          }}
        >
          <Facts
            items={[
              ["Subject", "Demo Patient A"],
              [
                "Example",
                amendment
                  ? "Please review the fictional record label."
                  : "The invented checklist is complete.",
              ],
              ["Source", "Demo patient perspective — unverified"],
              [
                "Target",
                amendment ? "Synthetic fixture version 1" : "Separate contribution preview",
              ],
            ]}
          />
          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={confirmed}
              onChange={(event) => setConfirmed(event.target.checked)}
            />
            I understand this only adds a fixed example to this browser tab.
          </label>
          <button
            className="button button-primary"
            type="submit"
            disabled={!confirmed || state.requests[kind] !== "Not submitted"}
          >
            Simulate {amendment ? "amendment request" : "contribution"}
          </button>
          <p className="form-status" role="status">
            Status: {state.requests[kind]}
          </p>
        </form>
      </Panel>
      <Panel title={amendment ? "History stays intact" : "Your voice, clearly attributed"}>
        <div className="panel-body">
          <span className="large-step">{amendment ? "02" : "01"}</span>
          <h3>
            {amendment
              ? "A request, not an overwrite."
              : "A contribution, not a signed clinical fact."}
          </h3>
          <p className="muted">
            {amendment
              ? "A future amendment journey would retain the original version, the request, the reviewing author’s decision and any statement of disagreement. No such backend process runs here."
              : "Patient-generated information must remain distinguishable from clinician-authored assertions. This preview does not insert content into a chart or notify a care team."}
          </p>
          <Link className="text-link" to="/patients/demo-a/history">
            Explore version history →
          </Link>
        </div>
      </Panel>
    </div>
  );
}

export function PortalPage() {
  const { pathname } = useLocation();
  const section = pathname.split("/")[2] ?? "";
  const { state } = usePrototype();
  return (
    <>
      <PageHeader
        eyebrow="Patient perspective / Demonstration"
        title="Your record. A clearer picture."
        description="Explore what a patient journey could feel like, using only Demo Patient A’s invented record."
        action={<Badge tone="blue">Perspective preview · not a login</Badge>}
      />
      <Tabs items={portalTabs} label="Patient perspective sections" />
      {section === "" && (
        <>
          <section className="portal-hero">
            <div>
              <p className="eyebrow">Hello, Demo Patient A</p>
              <h2>
                A place to understand
                <br />
                and participate in your care.
              </h2>
              <p>
                This is a fixed self-view preview, separate from any delegated-access simulation.
              </p>
              <ButtonLink to="/patients/demo-a">Explore the invented record</ButtonLink>
            </div>
            <span className="portal-emblem" aria-hidden="true">
              A
            </span>
          </section>
          <div className="three-columns">
            {[
              {
                title: "Your record",
                text: "See authors, source versions and custodians.",
                to: "/patients/demo-a/history",
                action: "View provenance",
              },
              {
                title: "Your sharing choices",
                text: "Explore explicit scope, purpose and expiry.",
                to: "/patient-portal/sharing",
                action: "Explore sharing",
              },
              {
                title: "Your contributions",
                text: "See how a contribution differs from a clinical fact.",
                to: "/patient-portal/contributions",
                action: "Add a demo contribution",
              },
            ].map((item) => (
              <Panel key={item.title} title={item.title}>
                <div className="panel-body">
                  <p>{item.text}</p>
                  <Link className="text-link" to={item.to}>
                    {item.action} →
                  </Link>
                </div>
              </Panel>
            ))}
          </div>
          <Notice title="Exports and downloads are unavailable">
            No cross-custodian entitlement, legal exception handling or export delivery is
            implemented. This screen is not an authenticated patient portal.
          </Notice>
        </>
      )}
      {section === "sharing" && (
        <>
          <GovernanceDemo embedded />
          <Notice title="No real Consent or delegated authority">
            The fixed read-only terms illustrate a narrow scope. Real narrowing, consent
            compilation, legal authority, export permissions and server-side enforcement are not
            connected.
          </Notice>
        </>
      )}
      {section === "representatives" && (
        <>
          <Panel
            title="Representatives & care relationships"
            subtitle="A separate identity for every person. No shared accounts."
          >
            <div className="panel-body">
              <Badge tone="amber">Authority not verified</Badge>
              <Facts
                items={[
                  ["Related person", "Demo representative — invented adult"],
                  ["Relationship", "Illustrative caregiver relationship only"],
                  ["Identity", "Separate identity required; not provisioned"],
                  ["Authority evidence", "Not provided"],
                  ["Scope and period", "None selected"],
                  ["Access", "Unavailable — no representative permission granted"],
                ]}
              />
            </div>
          </Panel>
          <Notice>
            Being listed as RelatedPerson is not access authority. Representative, minor, incapacity
            and jurisdiction rules remain deferred; this preview does not infer them.
          </Notice>
        </>
      )}
      {(section === "contributions" || section === "amendments") && (
        <RequestPreview
          key={section}
          kind={section === "contributions" ? "contribution" : "amendment"}
        />
      )}
      {section === "access-history" && (
        <>
          <Panel
            title="Understanding access history"
            subtitle="Illustrative transparency layout — no real access events are available."
          >
            <div className="table-wrap">
              <table>
                <caption className="sr-only">Fixed illustrative access-history examples</caption>
                <thead>
                  <tr>
                    <th>Example actor</th>
                    <th>Purpose</th>
                    <th>Illustrative scope</th>
                    <th>Source</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>Demo practitioner North</td>
                    <td>Demonstration</td>
                    <td>Fixed Patient v1 preview</td>
                    <td>
                      <Badge>Invented example</Badge>
                    </td>
                  </tr>
                  <tr>
                    <td>Demo patient</td>
                    <td>Self-view preview</td>
                    <td>Invented record only</td>
                    <td>
                      <Badge>Invented example</Badge>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </Panel>
          <Panel title="Your local request previews">
            <div className="panel-body">
              <Facts
                items={[
                  ["Contribution", state.requests.contribution],
                  ["Amendment request", state.requests.amendment],
                ]}
              />
            </div>
          </Panel>
          <Notice title="Not an audit log">
            These are invented examples, not evidence that a person accessed a record. Patient-safe
            transparency, disclosure history and protected backend audit remain unimplemented here.
          </Notice>
        </>
      )}
    </>
  );
}
