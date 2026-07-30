import { PRIMARY_TRANSITION, STATUS_LABELS, TRANSITIONS, TRANSITION_LABELS } from "../i18n.js";
import { avatarClass, formatDuration, getTimeContext, initials, timeRange } from "../utils.js";
import PhoneLink from "./PhoneLink.jsx";

export default function AppointmentCard({ appointment, busy, onSetStatus, onOpenDetails }) {
  const a = appointment;
  const durationMin = Math.round(
    (new Date(a.end_datetime) - new Date(a.start_datetime)) / 60000
  );
  const ctx = getTimeContext(a);
  const primary = PRIMARY_TRANSITION[a.status];
  const secondary = TRANSITIONS[a.status].filter((t) => t !== primary);

  return (
    <article
      className={`appt-card accent-${a.status} tone-${ctx.tone}`}
      role="button"
      tabIndex={0}
      onClick={() => onOpenDetails(a)}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") onOpenDetails(a);
      }}
    >
      <div className={`avatar ${avatarClass(a.customer.full_name)}`}>
        {initials(a.customer.full_name)}
      </div>

      <div className="appt-main">
        <div className="appt-card-top">
          <div>
            <div className="appt-time">{timeRange(a.start_datetime, a.end_datetime)}</div>
            <div className="appt-duration muted small">{formatDuration(durationMin)}</div>
          </div>
          <span className={`badge ${a.status}`}>
            <span className="dot" /> {STATUS_LABELS[a.status]}
          </span>
        </div>

        {ctx.text && <div className={`time-context ${ctx.tone}`}>{ctx.text}</div>}

        <div className="appt-line">
          <strong>{a.customer.full_name}</strong>
        </div>
        <div className="appt-line muted small">
          {a.service.name} · {a.employee.name}
        </div>
        <div className="appt-line">
          <PhoneLink phone={a.customer.phone} />
        </div>

        {(primary || secondary.length > 0) && (
          <div className="appt-actions">
            {primary && (
              <button
                className={`primary-chip ${primary}`}
                disabled={busy}
                onClick={(e) => {
                  e.stopPropagation();
                  onSetStatus(a.id, primary);
                }}
              >
                {TRANSITION_LABELS[primary]}
              </button>
            )}
            {secondary.length > 0 && (
              <button
                className="more-chip"
                disabled={busy}
                onClick={(e) => {
                  e.stopPropagation();
                  onOpenDetails(a);
                }}
              >
                Още
              </button>
            )}
          </div>
        )}
      </div>
    </article>
  );
}
