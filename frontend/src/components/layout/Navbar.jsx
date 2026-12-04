import { NavLink } from 'react-router-dom';
import { Bookmark, Clapperboard, Compass, Sparkles } from 'lucide-react';
import StatusBadge from '../common/StatusBadge';

export default function Navbar({ watchlistCount = 0, health }) {
  const linkClass = ({ isActive }) =>
    `inline-flex items-center gap-2 rounded-xl px-3.5 py-2 text-xs font-semibold transition sm:text-sm ${
      isActive
        ? 'bg-amber-500 text-slate-950 shadow'
        : 'text-slate-300 hover:text-white'
    }`;

  return (
    <header className="sticky top-0 z-30 border-b border-white/10 bg-slate-950/80 backdrop-blur-xl">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-3.5 sm:px-6">
        <NavLink to="/" className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-amber-500 text-slate-950 shadow-lg shadow-amber-500/20">
            <Clapperboard className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-lg font-bold tracking-tight text-white">
              CineMood
            </h1>
            <p className="text-[11px] text-slate-400">
              AI Mood Recommender & Watchlist
            </p>
          </div>
        </NavLink>

        <nav
          className="flex items-center gap-1 rounded-2xl border border-white/10 bg-slate-900/90 p-1"
          aria-label="Primary navigation"
        >
          <NavLink to="/" end className={linkClass}>
            <Compass className="h-4 w-4" />
            Discover
          </NavLink>

          <NavLink to="/watchlist" className={linkClass}>
            {({ isActive }) => (
              <>
                <Bookmark className="h-4 w-4" />
                Watchlist
                <span
                  className={`rounded-full px-1.5 py-0.5 text-[10px] font-bold ${
                    isActive
                      ? 'bg-slate-950/20 text-slate-950'
                      : 'bg-white/10 text-amber-300'
                  }`}
                >
                  {watchlistCount}
                </span>
              </>
            )}
          </NavLink>

          <NavLink to="/for-you" className={linkClass}>
            <Sparkles className="h-4 w-4" />
            For You
            <span className="hidden rounded-full border border-amber-400/30 bg-amber-500/15 px-1.5 py-0.5 text-[10px] font-semibold text-amber-300 sm:inline">
              Soon
            </span>
          </NavLink>
        </nav>

        <StatusBadge health={health} />
      </div>
    </header>
  );
}
