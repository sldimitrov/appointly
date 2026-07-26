import { useState } from "react";
import { api, errorLines } from "../api.js";
import { STATUS_LABELS, TRANSITIONS, TRANSITION_LABELS } from "../i18n.js";

function dateKey(iso) {
  const d = new Date(iso);
  return `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`;
}

function dayLabel(iso) {
  const d = new Date(iso);
  const today = new Date();
  const tomorrow = new Date();
  tomorrow.setDate(today.getDate() + 1);
  if (dateKey(iso) === dateKey(today)) return "Днес";
  if (dateKey(iso) === dateKey(tomorrow)) return "Утре";
  return d.toLocaleDateString("bg-BG", { weekday: "long", day: "numeric", month: "long" });
}

function timeRange(startIso, endIso) {
  const fmt = (iso) =>
    new Date(iso).toLocaleTimeString("bg-BG", { hour: "2-digit", minute: "2-digit" });
  return `${fmt(startIso)}–${fmt(endIso)}`;
}

function groupByDay(appointments) {
  const groups = [];
  let currentKey = null;
  for (const appt of appointments) {
    const key = dateKey(appt.start_datetime);
    if (key !== currentKey) {
      groups.push({ key, label: dayLabel(appt.start_datetime), items: [] });
      currentKey = key;
    }
    groups[groups.length - 1].items.push(appt);
  }
  return groups;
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
    return (
      <div className="empty-state">
        <p>Все още няма запазени часове.</p>
        <p className="muted small">Отидете на „Нов час“, за да запазите първия.</p>
      </div>
    );
  }

  const groups = groupByDay(appointments);

  return (
    <div className="stack">
      {error && (
        <div className="banner error">
          {error.map((line, i) => (
            <div key={i}>{line}</div>
          ))}
        </div>
      )}
      {groups.map((group) => (
        <div key={group.key}>
          <h3 className="day-heading">{group.label}</h3>
          <div className="card-list">
            {group.items.map((a) => (
              <article key={a.id} className="appt-card">
                <div className="appt-card-top">
                  <span className="appt-time">{timeRange(a.start_datetime, a.end_datetime)}</span>
                  <span className={`badge ${a.status}`}>
                    <span className="dot" /> {STATUS_LABELS[a.status]}
                  </span>
                </div>
                <div className="appt-card-body">
                  <div className="appt-line">
                    <strong>{a.customer.full_name}</strong>
                    <span className="muted"> · {a.customer.phone}</span>
                  </div>
                  <div className="appt-line muted">
                    {a.service.name} · {a.employee.name}
                  </div>
                </div>
                {TRANSITIONS[a.status].length > 0 && (
                  <div className="appt-actions">
                    {TRANSITIONS[a.status].map((next) => (
                      <button
                        key={next}
                        className={`chip-btn ${next}`}
                        disabled={busyId === a.id}
                        onClick={() => setStatus(a.id, next)}
                      >
                        {TRANSITION_LABELS[next]}
                      </button>
                    ))}
                  </div>
                )}
              </article>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
