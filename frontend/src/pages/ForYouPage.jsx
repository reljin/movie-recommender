import { useEffect, useState } from 'react';
import { Lock, Sparkles, TrendingUp } from 'lucide-react';
import { fetchWatchedRecommendationsScaffold } from '../api/recommendationsApi';

export default function ForYouPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    fetchWatchedRecommendationsScaffold()
      .then((res) => {
        if (active) setData(res);
      })
      .catch(() => {})
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div className="relative overflow-hidden rounded-3xl border border-amber-400/20 bg-slate-900/75 p-8 shadow-2xl">
        <div className="pointer-events-none absolute -right-16 -top-16 h-56 w-56 rounded-full bg-amber-500/10 blur-3xl" />

        <div className="relative z-10">
          <span className="inline-flex items-center gap-2 rounded-full border border-amber-400/30 bg-amber-500/10 px-3 py-1 text-xs font-semibold text-amber-300">
            <Lock className="h-3.5 w-3.5" />
            Coming Soon · Phase 2 Feature
          </span>

          <h2 className="mt-4 text-2xl font-bold text-white sm:text-3xl">
            {data?.title || 'Taste Profile Recommendations'}
          </h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-300 sm:text-base">
            {data?.message ||
              'Soon, CineMood will analyze the movies you mark as watched and your star ratings to automatically suggest films tailored to your personal taste.'}
          </p>

          <div className="mt-6 grid grid-cols-1 gap-3 sm:grid-cols-3">
            <div className="rounded-2xl border border-white/10 bg-slate-950/70 p-4">
              <p className="text-xs text-slate-400">Watched Logged</p>
              <p className="mt-1 text-2xl font-bold text-emerald-300">
                {loading ? '…' : data?.watched_count ?? 0}
              </p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-slate-950/70 p-4">
              <p className="text-xs text-slate-400">Movies Rated</p>
              <p className="mt-1 text-2xl font-bold text-amber-300">
                {loading ? '…' : data?.rated_count ?? 0}
              </p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-slate-950/70 p-4">
              <p className="text-xs text-slate-400">Top Watched Genres</p>
              <p className="mt-1 truncate text-sm font-semibold text-slate-200">
                {loading
                  ? '…'
                  : data?.top_genres?.length
                    ? data.top_genres.join(', ')
                    : 'Watch & rate films first'}
              </p>
            </div>
          </div>

          <div className="mt-6 rounded-2xl border border-white/10 bg-white/[0.03] p-5">
            <h3 className="flex items-center gap-2 text-sm font-semibold text-white">
              <TrendingUp className="h-4 w-4 text-amber-400" />
              What this engine will do next
            </h3>
            <ul className="mt-3 space-y-2 text-sm text-slate-300">
              {(
                data?.planned_capabilities || [
                  'Analyze your 4–5 star favorites vs lower-rated watches',
                  'Extract tone, pacing, and genre signals via Claude',
                  'Automatically exclude movies already on your watchlist or watched history',
                ]
              ).map((item) => (
                <li key={item} className="flex items-start gap-2.5">
                  <Sparkles className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>

          <button
            type="button"
            disabled
            className="mt-6 inline-flex cursor-not-allowed items-center gap-2 rounded-xl border border-white/10 bg-white/5 px-5 py-2.5 text-sm font-semibold text-slate-400"
          >
            <Lock className="h-4 w-4" />
            Generate From My Watched List (Coming Soon)
          </button>
        </div>
      </div>
    </div>
  );
}
