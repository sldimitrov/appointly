import { useCallback, useEffect, useState } from "react";
import { api, errorLines, getTokens, login, logout } from "./api.js";
import AppointmentForm from "./components/AppointmentForm.jsx";
import AppointmentList from "./components/AppointmentList.jsx";
import CustomerQuickAdd from "./components/CustomerQuickAdd.jsx";
import Login from "./components/Login.jsx";

export default function App() {
  const [user, setUser] = useState(null);
  const [booting, setBooting] = useState(true);
  const [appointments, setAppointments] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [employees, setEmployees] = useState([]);
  const [services, setServices] = useState([]);
  const [error, setError] = useState(null);

  const loadAll = useCallback(async () => {
    try {
      const [appts, custs, emps, svcs] = await Promise.all([
        api("/api/v1/appointments/"),
        api("/api/v1/customers/"),
        api("/api/v1/employees/"),
        api("/api/v1/services/"),
      ]);
      setAppointments(appts.results);
      setCustomers(custs.results);
      setEmployees(emps.results.filter((e) => e.active));
      setServices(svcs.results.filter((s) => s.active));
      setError(null);
    } catch (err) {
      setError(errorLines(err));
    }
  }, []);

  useEffect(() => {
    (async () => {
      if (getTokens()) {
        try {
          setUser(await api("/api/v1/auth/me/"));
        } catch {
          logout();
        }
      }
      setBooting(false);
    })();
  }, []);

  useEffect(() => {
    if (user) loadAll();
  }, [user, loadAll]);

  async function handleLogin(username, password) {
    await login(username, password);
    setUser(await api("/api/v1/auth/me/"));
  }

  function handleLogout() {
    logout();
    setUser(null);
  }

  if (booting) return <div className="center muted">Loading…</div>;
  if (!user) return <Login onLogin={handleLogin} />;

  return (
    <div className="shell">
      <header className="topbar">
        <h1>Appointly</h1>
        <div>
          <span className="muted">Signed in as {user.username}</span>
          <button className="ghost" onClick={handleLogout}>
            Log out
          </button>
        </div>
      </header>

      {error && (
        <div className="banner error">
          {error.map((line, i) => (
            <div key={i}>{line}</div>
          ))}
        </div>
      )}

      <main className="grid">
        <section className="card">
          <h2>New appointment</h2>
          <AppointmentForm
            customers={customers}
            employees={employees}
            services={services}
            onCreated={loadAll}
          />
          <hr />
          <h3>Quick-add customer</h3>
          <CustomerQuickAdd onCreated={loadAll} />
          <p className="muted small">
            Employees and services are managed in the Django admin.
          </p>
        </section>

        <section className="card wide">
          <h2>Appointments</h2>
          <AppointmentList appointments={appointments} onChanged={loadAll} />
        </section>
      </main>
    </div>
  );
}
