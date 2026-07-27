import { STATUS_LABELS, TRANSITIONS, TRANSITION_LABELS } from "../i18n.js";
import { formatDuration, getTimeContext, timeRange } from "../utils.js";
import BottomSheet from "./BottomSheet.jsx";
import PhoneLink from "./PhoneLink.jsx";

export default function AppointmentDetailsSheet({ appointment, busy, onSetStatus, onClose }) {
  return (
    <BottomSheet open={!!appointment} onClose={onClose} title="Детайли за часа">
      {appointment && <Details appointment={appointment} busy={busy} onSetStatus={onSetStatus} />}
    </BottomSheet>
  );
}

function Details({ appointment: a, busy, onSetStatus }) {
  const durationMin = Math.round(
    (new Date(a.end_datetime) - new Date(a.start_datetime)) / 60000
  );
  const ctx = getTimeContext(a);
  const actions = TRANSITIONS[a.status];

  return (
    <div className="stack">
      <div className="details-block">
        <div className="details-time">{timeRange(a.start_datetime, a.end_datetime)}</div>
        <div className="muted small">{formatDuration(durationMin)}</div>
        <span className={`badge ${a.status}`}>
          <span className="dot" /> {STATUS_LABELS[a.status]}
        </span>
        {ctx.text && <div className={`time-context ${ctx.tone}`}>{ctx.text}</div>}
      </div>

      <div className="details-block">
        <div className="details-label">Клиент</div>
        <div className="details-value">{a.customer.full_name}</div>
        <PhoneLink phone={a.customer.phone} />
      </div>

      <div className="details-block">
        <div className="row">
          <div>
            <div className="details-label">Услуга</div>
            <div className="details-value">{a.service.name}</div>
          </div>
          <div>
            <div className="details-label">Служител</div>
            <div className="details-value">{a.employee.name}</div>
          </div>
        </div>
      </div>

      {actions.length > 0 && (
        <div className="details-actions">
          {actions.map((next) => (
            <button
              key={next}
              className={`sheet-action ${next}`}
              disabled={busy}
              onClick={() => onSetStatus(a.id, next)}
            >
              {TRANSITION_LABELS[next]}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
