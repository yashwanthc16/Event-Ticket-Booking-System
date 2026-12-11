import { useCallback, useEffect, useState } from "react";
import { CalendarX2, CheckCircle2, Sparkles } from "lucide-react";
import { bookingsApi, eventsApi } from "../api/client";
import { BookingModal } from "../components/BookingModal";
import { EventCard } from "../components/EventCard";
import { EventSearchBar } from "../components/EventSearchBar";
import type { EventFilters, EventItem } from "../types/api";

const INITIAL_FILTERS: EventFilters = {
  category: "all",
  name: "",
  venue: "",
  min_price: "",
  max_price: "",
  start_date: "",
  end_date: "",
};

export function EventsDashboardPage() {
  const [events, setEvents] = useState<EventItem[]>([]);
  const [filters, setFilters] = useState<EventFilters>(INITIAL_FILTERS);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedEvent, setSelectedEvent] = useState<EventItem | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  const loadUpcoming = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await eventsApi.listUpcoming();
      setEvents(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load events.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadUpcoming();
  }, [loadUpcoming]);

  const handleSearch = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await eventsApi.search(filters);
      setEvents(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to search events.");
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFilters(INITIAL_FILTERS);
    loadUpcoming();
  };

  const handleConfirmBooking = async (eventId: number, tickets: number) => {
    const booking = await bookingsApi.book(eventId, tickets);
    setEvents((prev) =>
      prev.map((ev) =>
        ev.id === eventId
          ? { ...ev, seats_available: ev.seats_available - tickets }
          : ev
      )
    );
    setToast(
      `Confirmed ${booking.tickets} ticket(s) for ${booking.event.name}!`
    );
    setTimeout(() => setToast(null), 5000);
  };

  const availableSeatsTotal = events.reduce(
    (sum, item) => sum + item.seats_available,
    0
  );

  return (
    <div className="space-y-8">
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-indigo-700 via-indigo-600 to-violet-600 px-6 py-8 text-white shadow-lg sm:px-10">
        <div className="relative z-10 flex flex-col justify-between gap-6 md:flex-row md:items-center">
          <div className="max-w-2xl">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-indigo-100">
              <Sparkles className="h-3.5 w-3.5" />
              Upcoming Lineup
            </span>
            <h1 className="mt-3 text-3xl font-extrabold tracking-tight sm:text-4xl">
              Find your next live experience
            </h1>
            <p className="mt-2 text-sm text-indigo-100 sm:text-base">
              Filter by category, venue, date window, or budget and lock in your seats with instant confirmation.
            </p>
          </div>

          <div className="flex gap-4">
            <div className="rounded-2xl bg-white/15 px-5 py-3 backdrop-blur-xs">
              <span className="block text-xs text-indigo-100">Upcoming Events</span>
              <span className="text-2xl font-extrabold">{events.length}</span>
            </div>
            <div className="rounded-2xl bg-white/15 px-5 py-3 backdrop-blur-xs">
              <span className="block text-xs text-indigo-100">Open Seats</span>
              <span className="text-2xl font-extrabold">{availableSeatsTotal}</span>
            </div>
          </div>
        </div>
      </section>

      {toast && (
        <div className="flex items-center gap-2.5 rounded-2xl border border-emerald-200 bg-emerald-50 px-5 py-3.5 text-sm font-medium text-emerald-800 shadow-xs">
          <CheckCircle2 className="h-5 w-5 shrink-0 text-emerald-600" />
          <span>{toast}</span>
        </div>
      )}

      <EventSearchBar
        filters={filters}
        onChange={setFilters}
        onSearch={handleSearch}
        onReset={handleReset}
      />

      {error && (
        <div className="rounded-2xl border border-rose-200 bg-rose-50 px-5 py-4 text-sm text-rose-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((n) => (
            <div
              key={n}
              className="h-64 animate-pulse rounded-2xl border border-slate-200 bg-white p-6"
            />
          ))}
        </div>
      ) : events.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-16 text-center">
          <CalendarX2 className="h-10 w-10 text-slate-400" />
          <h3 className="mt-3 text-base font-semibold text-slate-900">
            No upcoming events match your criteria
          </h3>
          <p className="mt-1 text-sm text-slate-500">
            Try clearing your search filters or check back soon.
          </p>
          <button
            type="button"
            onClick={handleReset}
            className="mt-4 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700"
          >
            Show all upcoming events
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          {events.map((event) => (
            <EventCard
              key={event.id}
              event={event}
              onBookClick={(ev) => setSelectedEvent(ev)}
            />
          ))}
        </div>
      )}

      <BookingModal
        event={selectedEvent}
        onClose={() => setSelectedEvent(null)}
        onConfirm={handleConfirmBooking}
      />
    </div>
  );
}
