import { useState } from 'react';
import {
  Bookmark,
  BookmarkCheck,
  Clock,
  Loader2,
  Star,
} from 'lucide-react';
import MoviePoster from './MoviePoster';

export default function RecommendationCard({
  movie,
  savedRecord,
  isSaving,
  onSave,
}) {
  const [expanded, setExpanded] = useState(false);
  const isSaved = Boolean(savedRecord);

  return (
    <article className="group flex flex-col overflow-hidden rounded-2xl border border-white/10 bg-slate-900/75 shadow-lg transition hover:border-amber-400/35 hover:shadow-amber-500/5">
      <div className="relative">
        <MoviePoster
          title={movie.title}
          releaseYear={movie.release_year}
          posterUrl={movie.poster_url}
          genres={movie.genres}
          className="h-64 w-full"
        />
        {movie.tmdb_rating && (
          <div className="absolute right-3 top-3 z-20 inline-flex items-center gap-1 rounded-full border border-white/15 bg-black/75 px-2.5 py-1 text-xs font-semibold text-amber-300 backdrop-blur-md">
            <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
            {movie.tmdb_rating.toFixed(1)}
          </div>
        )}
      </div>

      <div className="flex flex-1 flex-col p-5">
        <div>
          <h4 className="text-lg font-bold leading-snug text-white">
            {movie.title}
          </h4>
          <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-slate-400">
            {movie.release_year && <span>{movie.release_year}</span>}
            {movie.runtime_minutes && (
              <span className="inline-flex items-center gap-1">
                <Clock className="h-3 w-3" />
                {movie.runtime_minutes}m
              </span>
            )}
          </div>
        </div>

        {movie.genres?.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {movie.genres.slice(0, 3).map((genre) => (
              <span
                key={genre}
                className="rounded-md bg-white/5 px-2 py-0.5 text-[11px] font-medium text-slate-300"
              >
                {genre}
              </span>
            ))}
          </div>
        )}

        {movie.llm_reason && (
          <div className="mt-3 rounded-xl border border-amber-400/20 bg-amber-500/10 p-3 text-xs leading-relaxed text-amber-100/90">
            <span className="mb-1 block text-[10px] font-semibold tracking-wider text-amber-300 uppercase">
              Why it fits your mood
            </span>
            {movie.llm_reason}
          </div>
        )}

        {movie.overview && (
          <div className="mt-3 flex-1">
            <p
              className={`text-xs leading-relaxed text-slate-400 ${
                expanded ? '' : 'line-clamp-3'
              }`}
            >
              {movie.overview}
            </p>
            {movie.overview.length > 140 && (
              <button
                type="button"
                onClick={() => setExpanded((prev) => !prev)}
                className="mt-1 text-[11px] font-medium text-amber-400 hover:text-amber-300"
              >
                {expanded ? 'Show less' : 'Read more'}
              </button>
            )}
          </div>
        )}

        <div className="mt-5 pt-2">
          <button
            type="button"
            disabled={isSaved || isSaving}
            onClick={() => onSave(movie)}
            className={`flex w-full items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold transition ${
              isSaved
                ? 'border border-emerald-500/30 bg-emerald-500/15 text-emerald-300'
                : 'bg-white/10 text-white hover:bg-amber-500 hover:text-slate-950'
            } disabled:cursor-default`}
          >
            {isSaving ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Saving...
              </>
            ) : isSaved ? (
              <>
                <BookmarkCheck className="h-4 w-4" />
                {savedRecord?.is_watched ? 'Saved · Watched' : 'In Watchlist'}
              </>
            ) : (
              <>
                <Bookmark className="h-4 w-4" />
                Save to Watchlist
              </>
            )}
          </button>
        </div>
      </div>
    </article>
  );
}
