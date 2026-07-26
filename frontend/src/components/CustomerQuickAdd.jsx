import { useState } from "react";
import { api, errorLines } from "../api.js";

export default function CustomerQuickAdd({ onCreated }) {
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [phone, setPhone] = useState("");
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await api("/api/v1/customers/", {
        method: "POST",
        body: { first_name: firstName, last_name: lastName, phone },
      });
      setFirstName("");
      setLastName("");
      setPhone("");
      onCreated();
    } catch (err) {
      setError(errorLines(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="stack">
      <div className="row">
        <label>
          First name
          <input value={firstName} onChange={(e) => setFirstName(e.target.value)} required />
        </label>
        <label>
          Last name
          <input value={lastName} onChange={(e) => setLastName(e.target.value)} />
        </label>
      </div>
      <label>
        Phone (international, e.g. +359881234567)
        <input value={phone} onChange={(e) => setPhone(e.target.value)} required />
      </label>
      {error && (
        <div className="banner error">
          {error.map((line, i) => (
            <div key={i}>{line}</div>
          ))}
        </div>
      )}
      <button className="ghost" disabled={busy}>
        {busy ? "Adding…" : "Add customer"}
      </button>
    </form>
  );
}
