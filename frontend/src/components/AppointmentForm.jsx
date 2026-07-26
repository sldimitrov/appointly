import { useState } from "react";
import { api, errorLines } from "../api.js";

export default function AppointmentForm({ customers, employees, services, onCreated }) {
  const [customerMode, setCustomerMode] = useState("existing");
  const [customer, setCustomer] = useState("");
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [phone, setPhone] = useState("");
  const [employee, setEmployee] = useState("");
  const [service, setService] = useState("");
  const [start, setStart] = useState("");
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [busy, setBusy] = useState(false);

  const selectedService = services.find((s) => s.id === service);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    setSuccess(false);
    try {
      let customerId = customer;
      if (customerMode === "new") {
        const created = await api("/api/v1/customers/", {
          method: "POST",
          body: { first_name: firstName, last_name: lastName, phone },
        });
        customerId = created.id;
      }

      // datetime-local gives naive local time; toISOString() makes it a
      // proper timezone-aware instant — the backend rejects naive datetimes.
      await api("/api/v1/appointments/", {
        method: "POST",
        body: {
          customer: customerId,
          employee,
          service,
          start_datetime: new Date(start).toISOString(),
        },
      });

      // Keep employee/service selected for quick back-to-back bookings;
      // reset the customer and time so the form is ready for the next client.
      setStart("");
      setCustomer("");
      setFirstName("");
      setLastName("");
      setPhone("");
      setCustomerMode("existing");
      setSuccess(true);
      onCreated();
    } catch (err) {
      setError(errorLines(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="stack">
      <h2 className="section-title">Нов час</h2>

      <div className="segmented">
        <button
          type="button"
          className={customerMode === "existing" ? "active" : ""}
          onClick={() => setCustomerMode("existing")}
        >
          Съществуващ клиент
        </button>
        <button
          type="button"
          className={customerMode === "new" ? "active" : ""}
          onClick={() => setCustomerMode("new")}
        >
          Нов клиент
        </button>
      </div>

      {customerMode === "existing" ? (
        <label>
          Клиент
          <select value={customer} onChange={(e) => setCustomer(e.target.value)} required>
            <option value="">Избери…</option>
            {customers.map((c) => (
              <option key={c.id} value={c.id}>
                {c.full_name} ({c.phone})
              </option>
            ))}
          </select>
        </label>
      ) : (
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
      )}
      {customerMode === "new" && (
        <label>
          Телефон
          <input
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            placeholder="+359888123456"
            required
          />
        </label>
      )}

      <label>
        Служител
        <select value={employee} onChange={(e) => setEmployee(e.target.value)} required>
          <option value="">Избери…</option>
          {employees.map((e2) => (
            <option key={e2.id} value={e2.id}>
              {e2.name}
            </option>
          ))}
        </select>
      </label>
      <label>
        Услуга
        <select value={service} onChange={(e) => setService(e.target.value)} required>
          <option value="">Избери…</option>
          {services.map((s) => (
            <option key={s.id} value={s.id}>
              {s.name} — {s.duration_minutes} мин — {s.price} лв
            </option>
          ))}
        </select>
      </label>
      <label>
        Начало
        <input
          type="datetime-local"
          value={start}
          onChange={(e) => setStart(e.target.value)}
          required
        />
      </label>
      {selectedService && start && (
        <p className="muted small">
          Часът ще приключи {selectedService.duration_minutes} мин по-късно. Напомняне се
          изпраща автоматично.
        </p>
      )}

      {error && (
        <div className="banner error">
          {error.map((line, i) => (
            <div key={i}>{line}</div>
          ))}
        </div>
      )}
      {success && !error && <div className="banner success">Часът е запазен успешно.</div>}

      <button className="primary-btn" disabled={busy}>
        {busy ? "Запазване…" : "Запази часа"}
      </button>
    </form>
  );
}
