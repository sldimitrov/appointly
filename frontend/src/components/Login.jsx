import { useState } from "react";
import { errorLines } from "../api.js";

export default function Login({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await onLogin(username, password);
    } catch (err) {
      setError(errorLines(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-screen">
      <form className="auth-card" onSubmit={submit}>
        <div className="brand">Appointly</div>
        <p className="muted">Влезте с профила си на собственик</p>
        <label>
          Потребителско име
          <input
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            autoComplete="username"
            required
          />
        </label>
        <label>
          Парола
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete="current-password"
            required
          />
        </label>
        {error && (
          <div className="banner error">
            {error.map((line, i) => (
              <div key={i}>{line}</div>
            ))}
          </div>
        )}
        <button className="primary-btn" disabled={busy}>
          {busy ? "Влизане…" : "Вход"}
        </button>
      </form>
    </div>
  );
}
