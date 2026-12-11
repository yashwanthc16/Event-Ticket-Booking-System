import { CalendarClock, MapPin, Tag, Users } from "lucide-react";
import type { EventItem } from "../types/api";
import { formatCurrency, formatEventDateTime, isPastEvent } from "../utils/format";

interface EventCardProps {
  event: EventItem;
  onBookClick: (event: EventItem) => void;
}

const CATEGORY_STYLES: Record<string, string> = {
  concert: "bg-fuchsia-50 text-fuchsia-700 ring-fuchsia-200",
  conference: "bg-sky-50 text-sky-700 ring-sky-200",
  sports: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  theatre: "bg-amber-50 text-amber-700 ring-amber-200",
};

export function EventCard({ event, onBookClick }: EventCardProps) {
  const soldOut = event.seats_available <= 0;
  const started = isPastEvent(event.date_time);
  const disabled = soldOut || started;

  const badgeStyle =
    CATEGORY_STYLES[event.category.toLowerCase()] ??
    "bg-slate-100 text-slate-700 ring-slate-200";

  const buttonLabel = started ? "Event Started" : soldOut ? "Sold Out" : "Book";

  return (
    <article className="group flex flex-col justify-between rounded-2xl border border-slate-200/90 bg-white p-6 shadow-sm transition-all hover:-translate-y-0.5 hover:border-indigo-200 hover:shadow-md">
      <div>
        <div className="mb-4 flex items-center justify-between gap-2">
          <span
            className={`inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-semibold capitalize ring-1 ring-inset ${badgeStyle}`}
          >
            <Tag className="h-3 w-3" />
            {event.category}
          </span>
          <span className="rounded-md bg-slate-100 px-2 py-1 font-mono text-xs font-medium text-slate-600">
            {event.event_code}
          </span>
        </div>

        <h3 className="mb-3 line-clamp-2 text-lg font-bold text-slate-900 group-hover:text-indigo-700">
          {event.name}
        </h3>

        <dl className="space-y-2 text-sm text-slate-600">
          <div className="flex items-start gap-2">
            <MapPin className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
            <dd>{event.venue}</dd>
          </div>
          <div className="flex items-start gap-2">
            <CalendarClock className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
            <dd>{formatEventDateTime(event.date_time)}</dd>
          </div>
          <div className="flex items-center gap-2">
            <Users className="h-4 w-4 shrink-0 text-slate-400" />
            <dd>
              {soldOut ? (
                <span className="font-semibold text-rose-600">0 seats remaining</span>
              ) : event.seats_available <= 10 ? (
                <span className="font-semibold text-amber-600">
                  Only {event.seats_available} seats left
                </span>
              ) : (
                <span>{event.seats_available} seats available</span>
              )}
            </dd>
          </div>
        </dl>
      </div>

      <div className="mt-6 flex items-center justify-between border-t border-slate-100 pt-4">
        <div>
          <span className="block text-xs font-medium uppercase tracking-wider text-slate-400">
            Ticket Price
          </span>
          <span className="text-xl font-extrabold text-slate-900">
            {formatCurrency(event.ticket_price)}
          </span>
        </div>

        <button
          type="button"
          disabled={disabled}
          onClick={() => onBookClick(event)}
          className={`rounded-xl px-5 py-2.5 text-sm font-semibold transition ${
            disabled
              ? "cursor-not-allowed bg-slate-100 text-slate-400"
              : "bg-indigo-600 text-white shadow-sm hover:bg-indigo-700 active:scale-[0.98]"
          }`}
        >
          {buttonLabel}
        </button>
      </div>
    </article>
  );
}
