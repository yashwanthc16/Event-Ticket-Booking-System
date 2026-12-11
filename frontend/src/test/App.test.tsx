import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "../App";
import { EventCard } from "../components/EventCard";
import { MyBookingsPage } from "../pages/MyBookingsPage";
import type { BookingItem, EventItem } from "../types/api";

const futureIso = new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString();
const pastIso = new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString();

const makeEvent = (overrides: Partial<EventItem> = {}): EventItem => ({
  id: 1,
  event_code: "CON-01",
  name: "Jazz in the Park",
  venue: "Central Lawn",
  category: "concert",
  date_time: futureIso,
  ticket_price: 55,
  seats_available: 25,
  created_at: futureIso,
  updated_at: futureIso,
  ...overrides,
});

describe("EventCard", () => {
  it("enables Book button for upcoming event with seats", () => {
    const onBook = vi.fn();
    render(<EventCard event={makeEvent()} onBookClick={onBook} />);

    const button = screen.getByRole("button", { name: /^book$/i });
    expect(button).toBeEnabled();
    fireEvent.click(button);
    expect(onBook).toHaveBeenCalledTimes(1);
  });

  it("disables Book button when event is sold out", () => {
    render(<EventCard event={makeEvent({ seats_available: 0 })} onBookClick={vi.fn()} />);
    const button = screen.getByRole("button", { name: /sold out/i });
    expect(button).toBeDisabled();
  });

  it("disables Book button when event has already started", () => {
    render(<EventCard event={makeEvent({ date_time: pastIso })} onBookClick={vi.fn()} />);
    const button = screen.getByRole("button", { name: /event started/i });
    expect(button).toBeDisabled();
  });
});

describe("App authentication and dashboard flow", () => {
  beforeEach(() => {
    localStorage.clear();
    vi.restoreAllMocks();
  });

  it("renders login view by default and switches to registration form", () => {
    render(<App />);

    expect(screen.getByRole("heading", { name: /welcome back/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /create account/i }));
    expect(screen.getByLabelText(/full name/i)).toBeInTheDocument();
  });

  it("logs in and displays upcoming events dashboard", async () => {
    const fetchMock = vi.fn().mockImplementation((input: RequestInfo | URL) => {
      const url = String(input);
      if (url.endsWith("/api/auth/login")) {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              access_token: "fake-jwt",
              token_type: "bearer",
              user: {
                id: 1,
                name: "Alice",
                email: "alice@example.com",
                role: "user",
                created_at: futureIso,
              },
            }),
            { status: 200, headers: { "Content-Type": "application/json" } }
          )
        );
      }
      if (url.endsWith("/api/events")) {
        return Promise.resolve(
          new Response(JSON.stringify([makeEvent()]), {
            status: 200,
            headers: { "Content-Type": "application/json" },
          })
        );
      }
      return Promise.resolve(new Response("[]", { status: 200 }));
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    fireEvent.change(screen.getByLabelText(/email address/i), {
      target: { value: "alice@example.com" },
    });
    fireEvent.change(screen.getByLabelText(/password/i), {
      target: { value: "Password123!" },
    });
    const signInButtons = screen.getAllByRole("button", { name: /^sign in$/i });
    fireEvent.click(signInButtons[signInButtons.length - 1]);

    await waitFor(() => {
      expect(screen.getByText("Jazz in the Park")).toBeInTheDocument();
    });
    expect(screen.queryByText(/admin studio/i)).not.toBeInTheDocument();
  });
});

describe("MyBookingsPage cancellation button rules", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("shows Cancel button only for upcoming confirmed bookings", async () => {
    const bookings: BookingItem[] = [
      {
        id: 10,
        user_id: 1,
        event_id: 1,
        tickets: 2,
        total_price: 110,
        booked_at: futureIso,
        status: "confirmed",
        event: makeEvent({ id: 1, name: "Upcoming Show", date_time: futureIso }),
      },
      {
        id: 11,
        user_id: 1,
        event_id: 2,
        tickets: 1,
        total_price: 55,
        booked_at: futureIso,
        status: "cancelled",
        event: makeEvent({ id: 2, name: "Cancelled Show", date_time: futureIso }),
      },
      {
        id: 12,
        user_id: 1,
        event_id: 3,
        tickets: 1,
        total_price: 55,
        booked_at: pastIso,
        status: "confirmed",
        event: makeEvent({ id: 3, name: "Past Show", date_time: pastIso }),
      },
    ];

    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify(bookings), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        })
      )
    );

    render(<MyBookingsPage />);

    await waitFor(() => {
      expect(screen.getByText("Upcoming Show")).toBeInTheDocument();
    });
    expect(screen.getByText("Cancelled Show")).toBeInTheDocument();
    expect(screen.getByText("Past Show")).toBeInTheDocument();

    const cancelButtons = screen.getAllByRole("button", { name: /^cancel$/i });
    expect(cancelButtons).toHaveLength(1);
  });
});
