import type {
  AuthResponse,
  BookingItem,
  EventFilters,
  EventItem,
  EventPayload,
  User,
} from "../types/api";

const API_BASE = import.meta.env.VITE_API_URL ?? "";
const TOKEN_STORAGE_KEY = "ticketflow_token";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers);
  if (!headers.has("Content-Type") && options.body) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  const contentType = response.headers.get("content-type") ?? "";
  const data = contentType.includes("application/json")
    ? await response.json()
    : null;

  if (!response.ok) {
    const detail =
      data && typeof data === "object" && "detail" in data
        ? Array.isArray(data.detail)
          ? data.detail.map((err: { msg?: string }) => err.msg).join(", ")
          : String(data.detail)
        : `Request failed with status ${response.status}`;
    throw new ApiError(detail, response.status);
  }

  return data as T;
}

export const authApi = {
  register: (payload: { name: string; email: string; password: string }) =>
    request<AuthResponse>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  login: (payload: { email: string; password: string }) =>
    request<AuthResponse>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  me: () => request<User>("/api/auth/me"),
};

export const eventsApi = {
  listUpcoming: () => request<EventItem[]>("/api/events"),

  search: (filters: EventFilters) => {
    const params = new URLSearchParams();
    if (filters.name?.trim()) params.set("name", filters.name.trim());
    if (filters.venue?.trim()) params.set("venue", filters.venue.trim());
    if (filters.category?.trim() && filters.category !== "all") {
      params.set("category", filters.category.trim());
    }
    if (filters.start_date) {
      params.set("start_date", new Date(filters.start_date).toISOString());
    }
    if (filters.end_date) {
      const end = new Date(filters.end_date);
      end.setHours(23, 59, 59, 999);
      params.set("end_date", end.toISOString());
    }
    if (filters.min_price) params.set("min_price", filters.min_price);
    if (filters.max_price) params.set("max_price", filters.max_price);

    const query = params.toString();
    return request<EventItem[]>(query ? `/api/events/search?${query}` : "/api/events");
  },

  create: (payload: EventPayload) =>
    request<EventItem>("/api/events", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  update: (id: number, payload: Partial<EventPayload>) =>
    request<EventItem>(`/api/events/${id}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  remove: (id: number) =>
    request<{ message: string }>(`/api/events/${id}`, {
      method: "DELETE",
    }),

  addSeats: (id: number, seats: number) =>
    request<EventItem>(`/api/events/${id}/add-seats`, {
      method: "POST",
      body: JSON.stringify({ seats }),
    }),
};

export const bookingsApi = {
  book: (eventId: number, tickets: number) =>
    request<BookingItem>(`/api/events/${eventId}/book`, {
      method: "POST",
      body: JSON.stringify({ tickets }),
    }),

  myBookings: () => request<BookingItem[]>("/api/bookings/me"),

  cancel: (bookingId: number) =>
    request<BookingItem>(`/api/bookings/${bookingId}/cancel`, {
      method: "POST",
    }),
};
