import { useCallback, useEffect, useState } from "react";
import { CheckCircle2, Edit3, Plus, PlusCircle, Trash2 } from "lucide-react";
import { eventsApi } from "../api/client";
import type { EventItem, EventPayload } from "../types/api";
import { formatCurrency, formatEventDateTime, toDateTimeLocalValue } from "../utils/format";

interface EventFormState {
  event_code: string;
  name: string;
  venue: string;
  category: string;
  date_time: string;
  ticket_price: string;
  seats_available: string;
}

const EMPTY_FORM: EventFormState = {
  event_code: "",
  name: "",
  venue: "",
  category: "concert",
  date_time: "",
  ticket_price: "",
  seats_available: "",
};

export function AdminPage() {
  const [events, setEvents] = useState<EventItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState<EventFormState>(EMPTY_FORM);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [seatInputs, setSeatInputs] = useState<Record<number, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [toast, setToast] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(null), 5000);
  };

  const loadEvents = useCallback(async () => {
    setLoading(true);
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
    loadEvents();
  }, [loadEvents]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);

    const payload: EventPayload = {
      event_code: form.event_code.trim(),
      name: form.name.trim(),
      venue: form.venue.trim(),
      category: form.category,
      date_time: new Date(form.date_time).toISOString(),
      ticket_price: Number(form.ticket_price),
      seats_available: Number(form.seats_available),
    };

    try {
      if (editingId !== null) {
        await eventsApi.update(editingId, payload);
        showToast(`Updated event "${payload.name}".`);
        setEditingId(null);
      } else {
        await eventsApi.create(payload);
        showToast(`Created event "${payload.name}".`);
      }
      setForm(EMPTY_FORM);
      await loadEvents();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save event.");
    } finally {
      setSubmitting(false);
    }
  };

  const startEdit = (event: EventItem) => {
    setEditingId(event.id);
    setError(null);
    setForm({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      date_time: toDateTimeLocalValue(event.date_time),
      ticket_price: String(event.ticket_price),
      seats_available: String(event.seats_available),
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const handleDelete = async (event: EventItem) => {
    setError(null);
    try {
      await eventsApi.remove(event.id);
      setEvents((prev) => prev.filter((item) => item.id !== event.id));
      showToast(`Deleted event "${event.name}".`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete event.");
    }
  };

  const handleAddSeats = async (event: EventItem) => {
    const seats = Number(seatInputs[event.id] || 0);
    if (!Number.isInteger(seats) || seats < 1) {
      setError("Please enter a valid whole number of seats (>= 1) to add.");
      return;
    }
    setError(null);
    try {
      const updated = await eventsApi.addSeats(event.id, seats);
      setEvents((prev) => prev.map((ev) => (ev.id === event.id ? updated : ev)));
      setSeatInputs((prev) => ({ ...prev, [event.id]: "" }));
      showToast(`Added ${seats} seats to "${event.name}".`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to add seats.");
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-extrabold tracking-tight text-slate-900 sm:text-3xl">
          Admin Event Studio
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Create new events, update event details, replenish seat inventory, or remove events.
        </p>
      </div>

      {toast && (
        <div className="flex items-center gap-2.5 rounded-2xl border border-emerald-200 bg-emerald-50 px-5 py-3.5 text-sm font-medium text-emerald-800">
          <CheckCircle2 className="h-5 w-5 shrink-0 text-emerald-600" />
          <span>{toast}</span>
        </div>
      )}

      {error && (
        <div className="rounded-2xl border border-rose-200 bg-rose-50 px-5 py-4 text-sm text-rose-700">
          {error}
        </div>
      )}

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
        <div className="mb-5 flex items-center justify-between">
          <h2 className="flex items-center gap-2 text-lg font-bold text-slate-900">
            <PlusCircle className="h-5 w-5 text-indigo-600" />
            {editingId !== null ? "Edit Event" : "Create New Event"}
          </h2>
          {editingId !== null && (
            <button
              type="button"
              onClick={() => {
                setEditingId(null);
                setForm(EMPTY_FORM);
              }}
              className="text-sm font-semibold text-slate-500 hover:text-slate-800"
            >
              Cancel Edit
            </button>
          )}
        </div>

        <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-600">
              Event Code
            </label>
            <input
              type="text"
              required
              placeholder="CON-2026-99"
              value={form.event_code}
              onChange={(e) => setForm({ ...form, event_code: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm uppercase focus:border-indigo-500 focus:outline-none"
            />
          </div>

          <div className="sm:col-span-2">
            <label className="mb-1 block text-xs font-medium text-slate-600">
              Event Name
            </label>
            <input
              type="text"
              required
              placeholder="Neon Lights Electronic Tour"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="mb-1 block text-xs font-medium text-slate-600">
              Category
            </label>
            <select
              value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
            >
              <option value="concert">Concert</option>
              <option value="conference">Conference</option>
              <option value="sports">Sports</option>
              <option value="theatre">Theatre</option>
            </select>
          </div>

          <div className="sm:col-span-2">
            <label className="mb-1 block text-xs font-medium text-slate-600">
              Venue
            </label>
            <input
              type="text"
              required
              placeholder="Skyline Arena"
              value={form.venue}
              onChange={(e) => setForm({ ...form, venue: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="mb-1 block text-xs font-medium text-slate-600">
              Date & Time
            </label>
            <input
              type="datetime-local"
              required
              value={form.date_time}
              onChange={(e) => setForm({ ...form, date_time: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
            />
          </div>

          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="mb-1 block text-xs font-medium text-slate-600">
                Price ($)
              </label>
              <input
                type="number"
                min={0}
                step="0.01"
                required
                placeholder="50"
                value={form.ticket_price}
                onChange={(e) => setForm({ ...form, ticket_price: e.target.value })}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-medium text-slate-600">
                Seats
              </label>
              <input
                type="number"
                min={0}
                step={1}
                required
                placeholder="100"
                value={form.seats_available}
                onChange={(e) => setForm({ ...form, seats_available: e.target.value })}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
              />
            </div>
          </div>

          <div className="flex justify-end sm:col-span-2 lg:col-span-4">
            <button
              type="submit"
              disabled={submitting}
              className="rounded-xl bg-indigo-600 px-6 py-2.5 text-sm font-semibold text-white shadow-xs hover:bg-indigo-700 disabled:opacity-60"
            >
              {submitting
                ? "Saving..."
                : editingId !== null
                ? "Save Changes"
                : "Create Event"}
            </button>
          </div>
        </form>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white shadow-xs">
        <div className="border-b border-slate-200 px-6 py-4">
          <h2 className="text-lg font-bold text-slate-900">
            Manage Upcoming Events ({events.length})
          </h2>
        </div>

        {loading ? (
          <div className="p-6 text-sm text-slate-500">Loading events...</div>
        ) : events.length === 0 ? (
          <div className="p-6 text-sm text-slate-500">No upcoming events found.</div>
        ) : (
          <div className="divide-y divide-slate-100">
            {events.map((event) => (
              <div
                key={event.id}
                className="flex flex-col justify-between gap-4 px-6 py-4 lg:flex-row lg:items-center"
              >
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="rounded-md bg-slate-100 px-2 py-0.5 font-mono text-xs font-medium text-slate-600">
                      {event.event_code}
                    </span>
                    <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-xs font-semibold capitalize text-indigo-700">
                      {event.category}
                    </span>
                    <span className="text-xs text-slate-500">
                      {formatEventDateTime(event.date_time)}
                    </span>
                  </div>
                  <h3 className="mt-1 font-bold text-slate-900">{event.name}</h3>
                  <p className="text-sm text-slate-500">
                    {event.venue} · {formatCurrency(event.ticket_price)} ·{" "}
                    <span className="font-semibold text-slate-700">
                      {event.seats_available} seats available
                    </span>
                  </p>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-slate-50 p-1">
                    <input
                      type="number"
                      min={1}
                      step={1}
                      placeholder="+Seats"
                      aria-label={`Add seats for ${event.name}`}
                      value={seatInputs[event.id] ?? ""}
                      onChange={(e) =>
                        setSeatInputs((prev) => ({ ...prev, [event.id]: e.target.value }))
                      }
                      className="w-20 rounded-lg bg-white px-2 py-1 text-xs focus:outline-none"
                    />
                    <button
                      type="button"
                      onClick={() => handleAddSeats(event)}
                      className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-2.5 py-1 text-xs font-semibold text-white hover:bg-emerald-700"
                    >
                      <Plus className="h-3.5 w-3.5" />
                      Add
                    </button>
                  </div>

                  <button
                    type="button"
                    onClick={() => startEdit(event)}
                    className="inline-flex items-center gap-1 rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                  >
                    <Edit3 className="h-3.5 w-3.5" />
                    Edit
                  </button>

                  <button
                    type="button"
                    onClick={() => handleDelete(event)}
                    className="inline-flex items-center gap-1 rounded-xl border border-rose-200 bg-rose-50 px-3 py-1.5 text-xs font-semibold text-rose-700 hover:bg-rose-100"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                    Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
