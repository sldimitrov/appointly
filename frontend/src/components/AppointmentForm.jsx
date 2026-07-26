import { useState } from "react";
import { api, errorLines } from "../api.js";

export default function AppointmentForm({ customers, employees, services, onCreated }) {
  const [customer, setCustomer] = useState("");
  const [employee, setEmployee] = useState("");
  const [service, setService] = useState("");
  const [start, setStart] = useState("");
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  const selectedService = services.find((s) => s.id === service);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      // datetime-local gives naive local time; toISOString() makes it a
      // proper aware UTC instant — the backend rejects naive datetimes.
      await api("/api/v1/appointments/", {
        method: "POST",
        body: {
          customer,
          employee,
          service,
          start_datetime: new Date(start).toISOString(),
        },
      });
      setStart("");
      onCreated();
    } catch (err) {
      setError(errorLines(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="stack">
      <label>
        Customer
        <select value={customer} onChange={(e) => setCustomer(e.target.value)} required>
          <option value="">Select…</option>
          {customers.map((c) => (
            <option key={c.id} value={c.id}>
              {c.full_name} ({c.phone})
            </option>
          ))}
        </select>
      </label>
      <label>
        Employee
        <select value={employee} onChange={(e) => setEmployee(e.target.value)} required>
          <option value="">Select…</option>
          {employees.map((e2) => (
            <option key={e2.id} value={e2.id}>
              {e2.name}
            </option>
          ))}
        </select>
      </label>
      <label>
        Service
        <select value={service} onChange={(e) => setService(e.target.value)} required>
          <option value="">Select…</option>
          {services.map((s) => (
            <option key={s.id} value={s.id}>
              {s.name} — {s.duration_minutes} min — {s.price}
            </option>
          ))}
        </select>
      </label>
      <label>
        Start
        <input
          type="datetime-local"
          value={start}
          onChange={(e) => setStart(e.target.value)}
          required
        />
      </label>
      {selectedService && start && (
        <p className="muted small">
          Ends {selectedService.duration_minutes} min later; a reminder is scheduled
          automatically.
        </p>
      )}
      {error && (
        <div className="banner error">
          {error.map((line, i) => (
            <div key={i}>{line}</div>
          ))}
        </div>
      )}
      <button disabled={busy}>{busy ? "Booking…" : "Book appointment"}</button>
    </form>
  );
}
