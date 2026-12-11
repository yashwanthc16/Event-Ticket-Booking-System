import { RotateCcw, Search } from "lucide-react";
import type { EventFilters } from "../types/api";

interface EventSearchBarProps {
  filters: EventFilters;
  onChange: (next: EventFilters) => void;
  onSearch: () => void;
  onReset: () => void;
}

const CATEGORIES = ["all", "concert", "conference", "sports", "theatre"];

export function EventSearchBar({
  filters,
  onChange,
  onSearch,
  onReset,
}: EventSearchBarProps) {
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSearch();
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
    >
      <div className="mb-4 flex flex-wrap items-center gap-2">
        {CATEGORIES.map((category) => {
          const active = (filters.category ?? "all") === category;
          return (
            <button
              key={category}
              type="button"
              onClick={() => onChange({ ...filters, category })}
              className={`rounded-full px-3.5 py-1.5 text-xs font-semibold capitalize transition ${
                active
                  ? "bg-indigo-600 text-white shadow-xs"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200"
              }`}
            >
              {category === "all" ? "All Categories" : category}
            </button>
          );
        })}
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-6">
        <div className="lg:col-span-2">
          <label className="mb-1 block text-xs font-medium text-slate-500">
            Event Name
          </label>
          <input
            type="text"
            placeholder="Search by event name..."
            value={filters.name ?? ""}
            onChange={(e) => onChange({ ...filters, name: e.target.value })}
            className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
          />
        </div>

        <div>
          <label className="mb-1 block text-xs font-medium text-slate-500">
            Venue
          </label>
          <input
            type="text"
            placeholder="City, arena, hall..."
            value={filters.venue ?? ""}
            onChange={(e) => onChange({ ...filters, venue: e.target.value })}
            className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
          />
        </div>

        <div>
          <label className="mb-1 block text-xs font-medium text-slate-500">
            Price Range ($)
          </label>
          <div className="flex items-center gap-1.5">
            <input
              type="number"
              min={0}
              placeholder="Min"
              value={filters.min_price ?? ""}
              onChange={(e) => onChange({ ...filters, min_price: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-2.5 py-2 text-sm focus:border-indigo-500 focus:outline-none"
            />
            <span className="text-slate-400">-</span>
            <input
              type="number"
              min={0}
              placeholder="Max"
              value={filters.max_price ?? ""}
              onChange={(e) => onChange({ ...filters, max_price: e.target.value })}
              className="w-full rounded-xl border border-slate-200 px-2.5 py-2 text-sm focus:border-indigo-500 focus:outline-none"
            />
          </div>
        </div>

        <div>
          <label className="mb-1 block text-xs font-medium text-slate-500">
            From Date
          </label>
          <input
            type="date"
            value={filters.start_date ?? ""}
            onChange={(e) => onChange({ ...filters, start_date: e.target.value })}
            className="w-full rounded-xl border border-slate-200 px-2.5 py-2 text-sm focus:border-indigo-500 focus:outline-none"
          />
        </div>

        <div>
          <label className="mb-1 block text-xs font-medium text-slate-500">
            To Date
          </label>
          <input
            type="date"
            value={filters.end_date ?? ""}
            onChange={(e) => onChange({ ...filters, end_date: e.target.value })}
            className="w-full rounded-xl border border-slate-200 px-2.5 py-2 text-sm focus:border-indigo-500 focus:outline-none"
          />
        </div>
      </div>

      <div className="mt-4 flex items-center justify-end gap-2">
        <button
          type="button"
          onClick={onReset}
          className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-3.5 py-2 text-sm font-medium text-slate-600 hover:bg-slate-50"
        >
          <RotateCcw className="h-4 w-4" />
          Reset
        </button>
        <button
          type="submit"
          className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800"
        >
          <Search className="h-4 w-4" />
          Apply Filters
        </button>
      </div>
    </form>
  );
}
