import { useMemo, useState } from "react";
import { api, errorLines } from "../api.js";
import { avatarClass, initials } from "../utils.js";
import BottomSheet from "./BottomSheet.jsx";
import PhoneLink from "./PhoneLink.jsx";

export default function ClientsScreen({ customers, onChanged }) {
  const [query, setQuery] = useState("");
  const [addOpen, setAddOpen] = useState(false);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return customers;
    return customers.filter(
      (c) => c.full_name.toLowerCase().includes(q) || c.phone.includes(q)
    );
  }, [customers, query]);

  return (
    <div className="stack">
      <div className="clients-header">
        <input
          className="search-input"
          placeholder="Търси по име или телефон"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button className="ghost" onClick={() => setAddOpen(true)}>
          + Клиент
        </button>
      </div>

      {filtered.length === 0 ? (
        <div className="empty-state">
          <p>Няма намерени клиенти.</p>
        </div>
      ) : (
        <div className="card-list">
          {filtered.map((c) => (
            <div key={c.id} className="client-card">
              <div className={`avatar ${avatarClass(c.full_name)}`}>{initials(c.full_name)}</div>
              <div className="appt-main">
                <div className="appt-line">
                  <strong>{c.full_name}</strong>
                </div>
                <PhoneLink phone={c.phone} />
              </div>
            </div>
          ))}
        </div>
      )}

      <BottomSheet open={addOpen} onClose={() => setAddOpen(false)} title="Нов клиент">
        <AddClientForm
          onDone={() => {
            setAddOpen(false);
            onChanged();
          }}
        />
      </BottomSheet>
    </div>
  );
}

function AddClientForm({ onDone }) {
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
      onDone();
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
          Име
          <input value={firstName} onChange={(e) => setFirstName(e.target.value)} required />
        </label>
        <label>
          Фамилия
          <input value={lastName} onChange={(e) => setLastName(e.target.value)} />
        </label>
      </div>
      <label>
        Телефон
        <input
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
          placeholder="+359888123456"
          required
        />
      </label>
      {error && (
        <div className="banner error">
          {error.map((line, i) => (
            <div key={i}>{line}</div>
          ))}
        </div>
      )}
      <button className="primary-btn" disabled={busy}>
        {busy ? "Добавяне…" : "Добави клиент"}
      </button>
    </form>
  );
}
