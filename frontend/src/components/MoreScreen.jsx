export default function MoreScreen({ user, business, onLogout }) {
  return (
    <div className="stack">
      <div className="more-card">
        <div className="more-label">Профил</div>
        <div className="more-value">{user.username}</div>
        {user.email && <div className="muted small">{user.email}</div>}
      </div>

      {business && (
        <div className="more-card">
          <div className="more-label">Бизнес</div>
          <div className="more-value">{business.business_name}</div>
          {business.phone && <div className="muted small">{business.phone}</div>}
          {business.address && <div className="muted small">{business.address}</div>}
        </div>
      )}

      <div className="more-card">
        <div className="more-label">Часова зона</div>
        <div className="more-value">{business?.timezone || "Europe/Sofia"}</div>
      </div>

      <p className="muted small">
        Служители и услуги се управляват от административния панел.
      </p>

      <button className="ghost danger-btn" onClick={onLogout}>
        Изход
      </button>
    </div>
  );
}
