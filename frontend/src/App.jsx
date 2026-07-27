import { useCallback, useEffect, useState } from "react";
import { api, errorLines, getTokens, login, logout } from "./api.js";
import AppointmentForm from "./components/AppointmentForm.jsx";
import BottomNav from "./components/BottomNav.jsx";
import BottomSheet from "./components/BottomSheet.jsx";
import CalendarScreen from "./components/CalendarScreen.jsx";
import ClientsScreen from "./components/ClientsScreen.jsx";
import FloatingActionButton from "./components/FloatingActionButton.jsx";
import Login from "./components/Login.jsx";
import MoreScreen from "./components/MoreScreen.jsx";
import PullToRefresh from "./components/PullToRefresh.jsx";
import TodayScreen from "./components/TodayScreen.jsx";

export default function App() {
  const [user, setUser] = useState(null);
  const [booting, setBooting] = useState(true);
  const [tab, setTab] = useState("today");
  const [bookingOpen, setBookingOpen] = useState(false);
  const [appointments, setAppointments] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [employees, setEmployees] = useState([]);
  const [services, setServices] = useState([]);
  const [business, setBusiness] = useState(null);
  const [error, setError] = useState(null);
  const [refreshing, setRefreshing] = useState(false);

  const loadAll = useCallback(async () => {
    setRefreshing(true);
    try {
      const [appts, custs, emps, svcs, businesses] = await Promise.all([
        api("/api/v1/appointments/"),
        api("/api/v1/customers/"),
        api("/api/v1/employees/"),
        api("/api/v1/services/"),
        api("/api/v1/businesses/"),
      ]);
      setAppointments(appts.results);
      setCustomers(custs.results);
      setEmployees(emps.results.filter((e) => e.active));
      setServices(svcs.results.filter((s) => s.active));
      setBusiness(businesses.results?.[0] ?? null);
      setError(null);
    } catch (err) {
      setError(errorLines(err));
    } finally {
      setRefreshing(false);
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

  async function handleBooked() {
    setBookingOpen(false);
    await loadAll();
  }

  if (booting) return <div className="center muted">Зареждане…</div>;
  if (!user) return <Login onLogin={handleLogin} />;

  return (
    <div className="shell">
      <header className="topbar">
        <span className="brand">График</span>
        <div className="topbar-actions">
          <button className="icon-btn" onClick={loadAll} aria-label="Опресни" title="Опресни">
            <svg
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              className={refreshing ? "spin" : ""}
            >
              <path d="M21 12a9 9 0 1 1-3-6.7" strokeLinecap="round" />
              <path d="M21 4v5h-5" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </button>
        </div>
      </header>

      <PullToRefresh onRefresh={loadAll} className="content">
        {error && (
          <div className="banner error">
            {error.map((line, i) => (
              <div key={i}>{line}</div>
            ))}
          </div>
        )}

        {tab === "today" && (
          <TodayScreen
            appointments={appointments}
            onChanged={loadAll}
            onCreateClick={() => setBookingOpen(true)}
          />
        )}
        {tab === "calendar" && (
          <CalendarScreen appointments={appointments} onChanged={loadAll} />
        )}
        {tab === "clients" && <ClientsScreen customers={customers} onChanged={loadAll} />}
        {tab === "more" && (
          <MoreScreen user={user} business={business} onLogout={handleLogout} />
        )}
      </PullToRefresh>

      <FloatingActionButton onClick={() => setBookingOpen(true)} />
      <BottomNav active={tab} onChange={setTab} />

      <BottomSheet open={bookingOpen} onClose={() => setBookingOpen(false)} title="Нов час">
        <AppointmentForm
          customers={customers}
          employees={employees}
          services={services}
          onCreated={handleBooked}
        />
      </BottomSheet>
    </div>
  );
}
