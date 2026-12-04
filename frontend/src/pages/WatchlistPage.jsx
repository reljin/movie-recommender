import { Film, Search } from 'lucide-react';
import WatchlistCard from '../components/movies/WatchlistCard';

export default function WatchlistPage({
  items,
  stats,
  loading,
  filterStatus,
  setFilterStatus,
  searchQuery,
  setSearchQuery,
  sortBy,
  setSortBy,
  onToggleWatched,
  onRateMovie,
  onSaveNotes,
  onRemoveMovie,
}) {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div className="rounded-2xl border border-white/10 bg-slate-900/70 p-4">
          <p className="text-xs font-medium text-slate-400">Saved Movies</p>
          <p className="mt-1 text-2xl font-bold text-white">
            {stats.total ?? items.length}
          </p>
        </div>
        <div className="rounded-2xl border border-white/10 bg-slate-900/70 p-4">
          <p className="text-xs font-medium text-slate-400">To Watch</p>
          <p className="mt-1 text-2xl font-bold text-amber-300">
            {stats.to_watch ?? 0}
          </p>
        </div>
        <div className="rounded-2xl border border-white/10 bg-slate-900/70 p-4">
          <p className="text-xs font-medium text-slate-400">Watched</p>
          <p className="mt-1 text-2xl font-bold text-emerald-300">
            {stats.watched ?? 0}
          </p>
        </div>
        <div className="rounded-2xl border border-white/10 bg-slate-900/70 p-4">
          <p className="text-xs font-medium text-slate-400">Your Avg Rating</p>
          <p className="mt-1 text-2xl font-bold text-white">
            {stats.average_rating != null ? `${stats.average_rating} ★` : '—'}
          </p>
        </div>
      </div>

      <div className="flex flex-col gap-3 rounded-2xl border border-white/10 bg-slate-900/60 p-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-wrap gap-2">
          {[
            { id: 'all', label: `All (${stats.total ?? 0})` },
            { id: 'to_watch', label: `To Watch (${stats.to_watch ?? 0})` },
            { id: 'watched', label: `Watched (${stats.watched ?? 0})` },
          ].map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setFilterStatus(tab.id)}
              className={`rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
                filterStatus === tab.id
                  ? 'bg-amber-500 text-slate-950'
                  : 'bg-white/5 text-slate-300 hover:bg-white/10'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="flex flex-1 flex-col gap-2 sm:max-w-md sm:flex-row">
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search title or genre..."
              className="w-full rounded-xl border border-white/10 bg-slate-950/80 py-2 pl-9 pr-3 text-xs text-white placeholder:text-slate-500 focus:border-amber-400/60 focus:outline-none"
            />
          </div>
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="rounded-xl border border-white/10 bg-slate-950/80 px-3 py-2 text-xs text-slate-200 focus:border-amber-400/60 focus:outline-none"
          >
            <option value="newest">Sort: Recently Added</option>
            <option value="rating">Sort: Highest Rated</option>
            <option value="title">Sort: Title A–Z</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="space-y-4">
          {[1, 2, 3].map((idx) => (
            <div
              key={idx}
              className="h-40 animate-pulse rounded-2xl border border-white/10 bg-slate-900/50"
            />
          ))}
        </div>
      ) : items.length === 0 ? (
        <div className="rounded-3xl border border-dashed border-white/10 bg-slate-900/30 px-6 py-14 text-center">
          <Film className="mx-auto h-9 w-9 text-slate-600" />
          <h3 className="mt-3 text-base font-semibold text-white">
            No movies match this view
          </h3>
          <p className="mx-auto mt-1 max-w-md text-sm text-slate-400">
            Save movies from the Discover page to track what you want to watch, mark them as watched, and rate them.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {items.map((movie) => (
            <WatchlistCard
              key={movie.id}
              movie={movie}
              onToggleWatched={onToggleWatched}
              onRateMovie={onRateMovie}
              onSaveNotes={onSaveNotes}
              onRemoveMovie={onRemoveMovie}
            />
          ))}
        </div>
      )}
    </div>
  );
}
