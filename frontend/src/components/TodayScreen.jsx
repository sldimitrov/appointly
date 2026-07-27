import { useEffect, useMemo, useRef, useState } from "react";
import { api, errorLines } from "../api.js";
import { dayLabel, groupByDay, splitByBucket, timeRange } from "../utils.js";
import AppointmentCard from "./AppointmentCard.jsx";
import AppointmentDetailsSheet from "./AppointmentDetailsSheet.jsx";

const CHIPS = [
  { key: "today", label: "Днес" },
  { key: "tomorrow", label: "Утре" },
  { key: "upcoming", label: "Предстоящи" },
];

const ACTIVE = new Set(["scheduled", "confirmed"]);

export default function TodayScreen({ appointments, onChanged, onCreateClick }) {
  const [chip, setChip] = useState("today");
  const [error, setError] = useState(null);
  const [busyId, setBusyId] = useState(null);
  const [detailsFor, setDetailsFor] = useState(null);
  const nowRef = useRef(null);

  const buckets = useMemo(() => splitByBucket(appointments), [appointments]);

  const nextUpcoming = useMemo(() => {
    const now = new Date();
    return appointments
      .filter((a) => ACTIVE.has(a.status) && new Date(a.start_datetime) >= now)
      .sort((a, b) => new Date(a.start_datetime) - new Date(b.start_datetime))[0];
  }, [appointments]);

  useEffect(() => {
    if (chip === "today" && nowRef.current) {
      nowRef.current.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }, [chip, appointments.length]);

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

  const list = buckets[chip] || [];
  const now = new Date();

  let beforeNow = [];
  let afterNow = [];
  if (chip === "today") {
    for (const a of list) {
      (new Date(a.end_datetime) < now ? beforeNow : afterNow).push(a);
    }
  }

  const nextIsElsewhere =
    nextUpcoming && chip !== "upcoming" && !list.some((a) => a.id === nextUpcoming.id);

  return (
    <div className="stack">
      <div className="counts-row">
        {CHIPS.map((c) => (
          <button
            key={c.key}
            className={`count-chip ${chip === c.key ? "active" : ""}`}
            onClick={() => setChip(c.key)}
          >
            {c.label} <span className="count-num">{buckets[c.key]?.length ?? 0}</span>
          </button>
        ))}
      </div>

      {nextIsElsewhere && (
        <button className="next-banner" onClick={() => setDetailsFor(nextUpcoming)}>
          <span className="next-banner-tag">Следващ час</span>
          <span>
            {timeRange(nextUpcoming.start_datetime, nextUpcoming.end_datetime)} ·{" "}
            {nextUpcoming.customer.full_name} · {dayLabel(nextUpcoming.start_datetime)}
          </span>
        </button>
      )}

      {error && (
        <div className="banner error">
          {error.map((line, i) => (
            <div key={i}>{line}</div>
          ))}
        </div>
      )}

      {list.length === 0 ? (
        <div className="empty-state">
          <p>{chip === "today" ? "Няма часове за днес." : "Няма часове тук."}</p>
          <button className="primary-btn" onClick={onCreateClick}>
            + Създай час
          </button>
        </div>
      ) : chip === "today" ? (
        <div className="card-list">
          {beforeNow.map((a) => (
            <div key={a.id} className="past-item">
              <AppointmentCard
                appointment={a}
                busy={busyId === a.id}
                onSetStatus={setStatus}
                onOpenDetails={setDetailsFor}
              />
            </div>
          ))}
          <div className="now-divider" ref={nowRef}>
            <span>Сега</span>
          </div>
          {afterNow.map((a) => (
            <div key={a.id} className={a.id === nextUpcoming?.id ? "next-item" : undefined}>
              {a.id === nextUpcoming?.id && <div className="next-tag">Следващ</div>}
              <AppointmentCard
                appointment={a}
                busy={busyId === a.id}
                onSetStatus={setStatus}
                onOpenDetails={setDetailsFor}
              />
            </div>
          ))}
        </div>
      ) : chip === "upcoming" ? (
        <div className="stack">
          {groupByDay(list).map((group) => (
            <div key={group.key}>
              <h3 className="day-heading">{group.label}</h3>
              <div className="card-list">
                {group.items.map((a) => (
                  <AppointmentCard
                    key={a.id}
                    appointment={a}
                    busy={busyId === a.id}
                    onSetStatus={setStatus}
                    onOpenDetails={setDetailsFor}
                  />
                ))}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="card-list">
          {list.map((a) => (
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
