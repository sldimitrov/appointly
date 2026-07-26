import { useState } from "react";
import { api, errorLines } from "../api.js";

const TRANSITIONS = {
  scheduled: ["confirmed", "cancelled", "completed", "no_show"],
  confirmed: ["completed", "cancelled", "no_show"],
  completed: [],
  cancelled: [],
  no_show: [],
};

const LABELS = {
  confirmed: "Confirm",
  cancelled: "Cancel",
  completed: "Complete",
  no_show: "No show",
};

function formatRange(startIso, endIso) {
  const start = new Date(startIso);
  const end = new Date(endIso);
  const day = start.toLocaleDateString(undefined, {
    weekday: "short",
    day: "numeric",
    month: "short",
  });
  const time = (d) => d.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" });
  return `${day} · ${time(start)}–${time(end)}`;
}

export default function AppointmentList({ appointments, onChanged }) {
  const [error, setError] = useState(null);
  const [busyId, setBusyId] = useState(null);

  async function setStatus(id, status) {
    setBusyId(id);
    setError(null);
    try {
      await api(`/api/v1/appointments/${id}/status/`, { method: "POST", body: { status } });
      onChanged();
    } catch (err) {
      setError(errorLines(err));
    } finally {
      setBusyId(null);
    }
  }

  if (appointments.length === 0) {
    return <p className="muted">No appointments yet — book the first one on the left.</p>;
  }

  return (
    <>
      {error && (
        <div className="banner error">
          {error.map((line, i) => (
            <div key={i}>{line}</div>
          ))}
        </div>
      )}
      <table>
        <thead>
          <tr>
            <th>When</th>
            <th>Customer</th>
            <th>Employee</th>
            <th>Service</th>
            <th>Status</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {appointments.map((a) => (
            <tr key={a.id}>
              <td>{formatRange(a.start_datetime, a.end_datetime)}</td>
              <td>
                {a.customer.full_name}
                <div className="muted small">{a.customer.phone}</div>
              </td>
              <td>{a.employee.name}</td>
              <td>{a.service.name}</td>
              <td>
                <span className={`badge ${a.status}`}>{a.status.replace("_", " ")}</span>
              </td>
              <td className="actions">
                {TRANSITIONS[a.status].map((next) => (
                  <button
                    key={next}
                    className={`ghost small-btn ${next}`}
                    disabled={busyId === a.id}
                    onClick={() => setStatus(a.id, next)}
                  >
                    {LABELS[next]}
                  </button>
                ))}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
