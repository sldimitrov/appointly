// Bulgarian labels shared across components.

export const STATUS_LABELS = {
  scheduled: "Насрочен",
  confirmed: "Потвърден",
  completed: "Завършен",
  cancelled: "Отказан",
  no_show: "Не се яви",
};

// Allowed next statuses, mirrors the backend's AppointmentService state machine.
export const TRANSITIONS = {
  scheduled: ["confirmed", "cancelled", "completed", "no_show"],
  confirmed: ["completed", "cancelled", "no_show"],
  completed: [],
  cancelled: [],
  no_show: [],
};

export const TRANSITION_LABELS = {
  confirmed: "Потвърди",
  cancelled: "Откажи",
  completed: "Завърши",
  no_show: "Не се яви",
};

// The single most common next step per status — rendered as the prominent
// button on the card. Everything else in TRANSITIONS[status] goes in the
// "Още" (more) menu.
export const PRIMARY_TRANSITION = {
  scheduled: "confirmed",
  confirmed: "completed",
  completed: null,
  cancelled: null,
  no_show: null,
};

// Translates API field names in error responses; the message text itself
// still comes from the backend (currently English).
export const FIELD_LABELS = {
  customer: "Клиент",
  employee: "Служител",
  service: "Услуга",
  start_datetime: "Начало",
  end_datetime: "Край",
  status: "Статус",
  phone: "Телефон",
  first_name: "Име",
  last_name: "Фамилия",
  email: "Имейл",
  username: "Потребителско име",
  password: "Парола",
  non_field_errors: "Грешка",
};
