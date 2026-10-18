import { useState } from "react";
import {
  applyDemo,
  canViewDemo,
  demoIntent,
  initialDemo,
  type DemoActor,
  type DemoCommand,
} from "./governance-demo";

export function GovernanceDemo({ embedded = false }: { embedded?: boolean }) {
  const Container = embedded ? "section" : "main";
  const Heading = embedded ? "h2" : "h1";
  const [actor, setActor] = useState<DemoActor>("patient");
  const [state, setState] = useState(initialDemo);
  const [message, setMessage] = useState("Simulation ready. No server access is requested.");
  const [intent] = useState(demoIntent);
  function act(command: DemoCommand, stale = false) {
    try {
      setState(applyDemo(state, actor, command, stale ? state.version - 1 : state.version));
      setMessage("Simulation updated. No patient record or server permission changed.");
    } catch {
      setMessage(
        stale
          ? "Simulation conflict. Refresh before retrying."
          : "This simulated action is unavailable.",
      );
    }
  }
  return (
    <Container className="governance-demo">
      {!embedded && (
        <header className="site-header">
          <a href="/">HiPerCare home</a>
          <span className="environment">Synthetic simulation</span>
        </header>
      )}
      <Heading>Explore record access</Heading>
      <p role="note">
        Simulation only: fixed invented data, no login, server connection, clinical advice, grant
        API or real permission changes. State is discarded when this page closes.
      </p>
      <fieldset>
        <legend>Simulated perspective (not a verified identity)</legend>
        {(["patient", "practitioner", "outsider"] as const).map((value) => (
          <label key={value}>
            <input
              type="radio"
              name="actor"
              value={value}
              checked={actor === value}
              onChange={() => setActor(value)}
            />
            {value}
          </label>
        ))}
      </fieldset>
      <section aria-labelledby="terms-title">
        <h2 id="terms-title">Review simulated terms</h2>
        <p>
          Recipient: Demo practitioner. Scope: {intent.resource_types.join(", ")} version 1,
          read-only. Purpose: demonstration. Expires one hour after the simulated request. No
          delegation, export, edits, signing or emergency access.
        </p>
        <p>
          Revocation illustrates stopping future delegated reads; it does not delete records or
          previous disclosures. The actual backend must independently authorize every request.
        </p>
        <p>
          Simulated grant: <strong>{state.status}</strong> · Version {state.version}
        </p>
        <div className="demo-actions">
          <button
            type="button"
            onClick={() => act("request")}
            disabled={actor !== "patient" || state.status !== "none"}
          >
            Request simulated grant
          </button>
          <button
            type="button"
            onClick={() => act("accept")}
            disabled={actor !== "practitioner" || state.status !== "pending"}
          >
            Accept simulated grant
          </button>
          <button
            type="button"
            onClick={() => act("revoke")}
            disabled={actor !== "patient" || !["active", "pending"].includes(state.status)}
          >
            Revoke simulated grant
          </button>
          <button type="button" onClick={() => act("accept", true)}>
            Simulate stale-version conflict
          </button>
          <button
            type="button"
            onClick={() => {
              setState(initialDemo);
              setMessage("Simulation reset.");
            }}
          >
            Reset simulation
          </button>
        </div>
        <p role="status" aria-live="polite">
          {message}
        </p>
      </section>
      <section aria-labelledby="record-title">
        <h2 id="record-title">Invented record preview</h2>
        {canViewDemo(actor, state) ? (
          <p>Demo Patient A · Synthetic record version 1. No medical content.</p>
        ) : (
          <p>Preview unavailable in this simulated perspective.</p>
        )}
      </section>
      <section aria-labelledby="history-title">
        <h2 id="history-title">Simulation history</h2>
        <p>This is local demonstration history, not an audit log or patient transparency export.</p>
        <ol>
          {state.history.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ol>
      </section>
    </Container>
  );
}
