import { useMemo, useState } from "react";
import { api, errorLines } from "../api.js";
import { dateKey, dayLabel } from "../utils.js";
import AppointmentCard from "./AppointmentCard.jsx";
import AppointmentDetailsSheet from "./AppointmentDetailsSheet.jsx";

function buildDays(count = 21) {
  const days = [];
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  for (let i = 0; i < count; i++) {
    const d = new Date(today);
    d.setDate(today.getDate() + i);
    days.push(d);
  }
  return days;
}

export default function CalendarScreen({ appointments, onChanged }) {
  const days = useMemo(() => buildDays(), []);
  const [selected, setSelected] = useState(() => dateKey(new Date()));
  const [busyId, setBusyId] = useState(null);
  const [detailsFor, setDetailsFor] = useState(null);
  const [error, setError] = useState(null);

  const dayAppointments = useMemo(
    () => appointments.filter((a) => dateKey(a.start_datetime) === selected),
    [appointments, selected]
  );

  async function setStatus(id, status) {
    setBusyId(id);
    setError(null);
    try {
      await api(`/api/v1/appointments/${id}/status/`, { method: "POST", body: { status } });
      setDetailsFor(null);
      onChanged();
    } catch (err) {
      setError(errorLines(err));
    } finally {
      setBusyId(null);
    }
  }

  return (
    <div className="stack">
      <div className="date-strip">
        {days.map((d) => {
          const key = dateKey(d);
          return (
            <button
              key={key}
              className={`date-chip ${key === selected ? "active" : ""}`}
              onClick={() => setSelected(key)}
            >
              <span className="date-chip-dow">
                {d.toLocaleDateString("bg-BG", { weekday: "short" })}
              </span>
              <span className="date-chip-num">{d.getDate()}</span>
            </button>
          );
        })}
      </div>

      <h3 className="day-heading">{dayLabel(days.find((d) => dateKey(d) === selected))}</h3>

      {error && (
        <div className="banner error">
          {error.map((line, i) => (
            <div key={i}>{line}</div>
          ))}
        </div>
      )}

      {dayAppointments.length === 0 ? (
        <div className="empty-state">
          <p>Няма часове за този ден.</p>
        </div>
      ) : (
        <div className="card-list">
          {dayAppointments.map((a) => (
            <AppointmentCard
              key={a.id}
              appointment={a}
              busy={busyId === a.id}
              onSetStatus={setStatus}
              onOpenDetails={setDetailsFor}
            />
          ))}
        </div>
      )}

      <AppointmentDetailsSheet
        appointment={detailsFor}
        busy={!!detailsFor && busyId === detailsFor.id}
        onSetStatus={setStatus}
        onClose={() => setDetailsFor(null)}
      />
    </div>
  );
}
