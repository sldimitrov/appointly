// Date/time/text helpers shared across the schedule screens.
// All formatting uses the bg-BG locale per the app's Bulgarian UI.

export function dateKey(iso) {
  const d = new Date(iso);
  return `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`;
}

export function isSameDay(isoA, isoB) {
  return dateKey(isoA) === dateKey(isoB);
}

export function dayLabel(iso) {
  const d = new Date(iso);
  const today = new Date();
  const tomorrow = new Date();
  tomorrow.setDate(today.getDate() + 1);
  if (isSameDay(iso, today)) return "Днес";
  if (isSameDay(iso, tomorrow)) return "Утре";
  return d.toLocaleDateString("bg-BG", { weekday: "long", day: "numeric", month: "long" });
}

export function timeRange(startIso, endIso) {
  const fmt = (iso) =>
    new Date(iso).toLocaleTimeString("bg-BG", { hour: "2-digit", minute: "2-digit" });
  return `${fmt(startIso)}–${fmt(endIso)}`;
}

export function formatDuration(minutes) {
  if (minutes < 60) return `${minutes} мин`;
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return m === 0 ? `${h} ч` : `${h} ч ${m} мин`;
}

export function groupByDay(appointments) {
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

// Splits appointments into Today / Tomorrow / Upcoming (everything after
// tomorrow) buckets for the counts row and chip filter. Past-dated items
// fall into their own bucket so they don't pollute "upcoming".
export function splitByBucket(appointments, now = new Date()) {
  const tomorrow = new Date(now);
  tomorrow.setDate(now.getDate() + 1);
  const buckets = { today: [], tomorrow: [], upcoming: [], past: [] };
  for (const appt of appointments) {
    const start = new Date(appt.start_datetime);
    if (isSameDay(appt.start_datetime, now)) buckets.today.push(appt);
    else if (isSameDay(appt.start_datetime, tomorrow)) buckets.tomorrow.push(appt);
    else if (start > now) buckets.upcoming.push(appt);
    else buckets.past.push(appt);
  }
  return buckets;
}

const ACTIVE_STATUSES = new Set(["scheduled", "confirmed"]);

// Computes the "starts in 10 min" / "started 5 min ago" / "overdue" context
// shown under the status badge, purely from timestamps — no backend status
// change needed for this.
export function getTimeContext(appointment, now = new Date()) {
  if (!ACTIVE_STATUSES.has(appointment.status)) return { text: null, tone: "inactive" };

  const start = new Date(appointment.start_datetime);
  const end = new Date(appointment.end_datetime);

  if (now < start) {
    const mins = Math.round((start - now) / 60000);
    if (mins <= 15) {
      return { text: mins <= 0 ? "Започва сега" : `Започва след ${mins} мин`, tone: "soon" };
    }
    return { text: null, tone: "upcoming" };
  }

  if (now <= end) {
    const mins = Math.max(0, Math.round((now - start) / 60000));
    return { text: mins < 1 ? "Начало точно сега" : `Започна преди ${mins} мин`, tone: "ongoing" };
  }

  const mins = Math.round((now - end) / 60000);
  return { text: `Просрочен с ${mins} мин`, tone: "overdue" };
}

export function initials(fullName) {
  const parts = fullName.trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) return "?";
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}

const AVATAR_PALETTE = ["a1", "a2", "a3", "a4", "a5", "a6"];

// Deterministic color per name so the same client always gets the same
// avatar color across screens/sessions.
export function avatarClass(name) {
  let sum = 0;
  for (const ch of name) sum += ch.charCodeAt(0);
  return AVATAR_PALETTE[sum % AVATAR_PALETTE.length];
}
