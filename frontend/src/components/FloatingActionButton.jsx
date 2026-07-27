export default function FloatingActionButton({ onClick }) {
  return (
    <button className="fab" onClick={onClick} aria-label="Нов час">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4">
        <path d="M12 5v14M5 12h14" strokeLinecap="round" />
      </svg>
    </button>
  );
}
