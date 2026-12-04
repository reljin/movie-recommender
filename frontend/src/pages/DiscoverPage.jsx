import { Loader2, Sparkles, Wand2 } from 'lucide-react';
import RecommendationCard from '../components/movies/RecommendationCard';
import { makeMovieKey } from '../utils/movieKeys';

const MOOD_PRESETS = [
  'Cozy rainy-day mystery with clever twists',
  'Mind-bending 90s sci-fi with a dark atmosphere',
  'Sharp dark comedy thriller that keeps escalating',
  'Emotional underdog drama that makes you root hard',
  'Atmospheric supernatural horror without cheap jump scares',
  'Whimsical animated comfort movie with great visuals',
];

export default function DiscoverPage({
  prompt,
  setPrompt,
  recommendations,
  meta,
  loading,
  error,
  excludeWatchlist,
  setExcludeWatchlist,
  count,
  setCount,
  onSearch,
  onSaveMovie,
  savingKeys,
  watchlistLookup,
}) {
  const handleSubmit = (e) => {
    e.preventDefault();
    if (!prompt.trim() || loading) return;
    onSearch(prompt.trim());
  };

  const handlePresetClick = (preset) => {
    setPrompt(preset);
    onSearch(preset);
  };

  return (
    <div className="space-y-8">
      <section className="relative overflow-hidden rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-2xl backdrop-blur-xl sm:p-8">
        <div className="pointer-events-none absolute -right-24 -top-24 h-64 w-64 rounded-full bg-amber-500/10 blur-3xl" />
        <div className="relative z-10 max-w-3xl">
          <div className="inline-flex items-center gap-2 rounded-full border border-amber-400/25 bg-amber-500/10 px-3 py-1 text-xs font-medium text-amber-300">
            <Sparkles className="h-3.5 w-3.5" />
            Mood-Driven Discovery · Claude + TMDb
          </div>
          <h2 className="mt-3 text-2xl font-bold tracking-tight text-white sm:text-3xl">
            What do you feel like watching tonight?
          </h2>
          <p className="mt-2 text-sm text-slate-400 sm:text-base">
            Describe a vibe, genre blend, era, pacing, or a movie you loved—and get curated picks enriched with TMDb ratings and details.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="relative z-10 mt-6 space-y-4">
          <div className="flex flex-col gap-3 sm:flex-row">
            <div className="relative flex-1">
              <textarea
                rows={2}
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSubmit(e);
                  }
                }}
                placeholder="e.g., Something atmospheric and mind-bending like Arrival, with great sound design and emotional weight..."
                className="w-full resize-none rounded-2xl border border-white/15 bg-slate-950/80 px-4 py-3 text-sm text-white placeholder:text-slate-500 focus:border-amber-400/70 focus:outline-none focus:ring-2 focus:ring-amber-400/20 sm:text-base"
              />
            </div>
            <button
              type="submit"
              disabled={loading || !prompt.trim()}
              className="inline-flex shrink-0 items-center justify-center gap-2 rounded-2xl bg-amber-500 px-6 py-3.5 text-sm font-semibold text-slate-950 shadow-lg shadow-amber-500/20 transition hover:bg-amber-400 disabled:cursor-not-allowed disabled:opacity-50 sm:self-stretch"
            >
              {loading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Curating...
                </>
              ) : (
                <>
                  <Wand2 className="h-4 w-4" />
                  Recommend
                </>
              )}
            </button>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-4 text-xs text-slate-400">
            <label className="inline-flex cursor-pointer items-center gap-2 select-none">
              <input
                type="checkbox"
                checked={excludeWatchlist}
                onChange={(e) => setExcludeWatchlist(e.target.checked)}
                className="h-4 w-4 rounded border-white/20 bg-slate-950 text-amber-500 focus:ring-amber-500/40"
              />
              <span>Skip movies already in my watchlist</span>
            </label>

            <div className="flex items-center gap-2">
              <span>Results:</span>
              {[4, 6, 8].map((n) => (
                <button
                  key={n}
                  type="button"
                  onClick={() => setCount(n)}
                  className={`rounded-lg px-2.5 py-1 font-medium transition ${
                    count === n
                      ? 'bg-amber-500/20 text-amber-300 ring-1 ring-amber-400/40'
                      : 'bg-white/5 text-slate-400 hover:bg-white/10 hover:text-slate-200'
                  }`}
                >
                  {n}
                </button>
              ))}
            </div>
          </div>
        </form>

        <div className="relative z-10 mt-5 flex flex-wrap items-center gap-2">
          <span className="text-xs font-medium text-slate-500">Try a mood:</span>
          {MOOD_PRESETS.map((preset) => (
            <button
              key={preset}
              type="button"
              disabled={loading}
              onClick={() => handlePresetClick(preset)}
              className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs text-slate-300 transition hover:border-amber-400/40 hover:bg-amber-500/10 hover:text-amber-200 disabled:opacity-50"
            >
              {preset}
            </button>
          ))}
        </div>
      </section>

      {error && (
        <div className="rounded-2xl border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">
          {error}
        </div>
      )}

      {meta && (
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-lg font-semibold text-white">
              Picks for <span className="text-amber-300">“{meta.prompt}”</span>
            </h3>
            <p className="text-xs text-slate-400">
              LLM engine:{' '}
              <span className="font-medium text-slate-200">
                {meta.llm_mode === 'anthropic'
                  ? `Anthropic (${meta.model})`
                  : 'Mock Mood Engine'}
              </span>
              {' · '}
              Metadata:{' '}
              <span className="font-medium text-slate-200">
                {meta.tmdb_mode === 'tmdb' ? 'TMDb Live API' : 'Mock Catalog'}
              </span>
            </p>
          </div>
        </div>
      )}

      {loading && (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: count }).map((_, idx) => (
            <div
              key={idx}
              className="animate-pulse overflow-hidden rounded-2xl border border-white/10 bg-slate-900/60"
            >
              <div className="aspect-[2/3] max-h-72 w-full bg-slate-800/80" />
              <div className="space-y-3 p-5">
                <div className="h-5 w-2/3 rounded bg-slate-800" />
                <div className="h-3 w-1/2 rounded bg-slate-800" />
                <div className="h-14 w-full rounded bg-slate-800/70" />
              </div>
            </div>
          ))}
        </div>
      )}

      {!loading && recommendations.length > 0 && (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {recommendations.map((movie) => {
            const movieKey = makeMovieKey(movie);
            const savedRecord =
              watchlistLookup.get(movieKey) || movie.watchlist_item;
            return (
              <RecommendationCard
                key={movieKey}
                movie={movie}
                savedRecord={savedRecord}
                isSaving={Boolean(savingKeys[movieKey])}
                onSave={(selected) => onSaveMovie(selected, movieKey)}
              />
            );
          })}
        </div>
      )}

      {!loading && recommendations.length === 0 && !error && (
        <div className="rounded-3xl border border-dashed border-white/10 bg-slate-900/30 px-6 py-14 text-center">
          <Sparkles className="mx-auto h-9 w-9 text-amber-400/70" />
          <h3 className="mt-3 text-base font-semibold text-white">
            Ready when you are
          </h3>
          <p className="mx-auto mt-1 max-w-md text-sm text-slate-400">
            Enter whatever you feel like watching above or tap one of the mood presets to get tailored movie recommendations.
          </p>
        </div>
      )}
    </div>
  );
}
