import { useState } from 'react';
import {
  CheckCircle2,
  Circle,
  Clock,
  Star,
  StickyNote,
  Trash2,
} from 'lucide-react';
import MoviePoster from './MoviePoster';
import StarRating from './StarRating';

export default function WatchlistCard({
  movie,
  onToggleWatched,
  onRateMovie,
  onSaveNotes,
  onRemoveMovie,
}) {
  const [isEditingNote, setIsEditingNote] = useState(false);
  const [noteDraft, setNoteDraft] = useState(movie.user_notes || '');

  const startEditingNote = () => {
    setNoteDraft(movie.user_notes || '');
    setIsEditingNote(true);
  };

  const commitNote = async () => {
    await onSaveNotes(movie.id, noteDraft);
    setIsEditingNote(false);
  };

  return (
    <article
      className={`group flex flex-col overflow-hidden rounded-2xl border transition sm:flex-row ${
        movie.is_watched
          ? 'border-emerald-500/25 bg-slate-900/65'
          : 'border-white/10 bg-slate-900/80'
      }`}
    >
      <MoviePoster
        title={movie.title}
        releaseYear={movie.release_year}
        posterUrl={movie.poster_url}
        genres={movie.genres}
        className="h-52 w-full shrink-0 sm:h-auto sm:w-44"
      />

      <div className="flex min-w-0 flex-1 flex-col justify-between p-5">
        <div>
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <h4 className="text-lg font-bold text-white">{movie.title}</h4>
                {movie.release_year && (
                  <span className="text-sm text-slate-400">
                    ({movie.release_year})
                  </span>
                )}
                {movie.is_watched && (
                  <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-300">
                    <CheckCircle2 className="h-3 w-3" />
                    Watched
                  </span>
                )}
              </div>

              <div className="mt-1.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-400">
                {movie.tmdb_rating && (
                  <span className="inline-flex items-center gap-1 text-amber-300">
                    <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                    TMDb {movie.tmdb_rating.toFixed(1)}
                  </span>
                )}
                {movie.runtime_minutes && (
                  <span className="inline-flex items-center gap-1">
                    <Clock className="h-3.5 w-3.5" />
                    {movie.runtime_minutes} min
                  </span>
                )}
                {movie.genres?.length > 0 && (
                  <span>{movie.genres.join(' · ')}</span>
                )}
              </div>
            </div>

            <div className="flex shrink-0 items-center gap-2">
              <button
                type="button"
                onClick={() => onToggleWatched(movie)}
                className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
                  movie.is_watched
                    ? 'border border-emerald-500/35 bg-emerald-500/15 text-emerald-300 hover:bg-emerald-500/25'
                    : 'border border-white/15 bg-white/5 text-slate-200 hover:border-amber-400/50 hover:bg-amber-500/15 hover:text-amber-200'
                }`}
              >
                {movie.is_watched ? (
                  <>
                    <CheckCircle2 className="h-4 w-4" />
                    Watched
                  </>
                ) : (
                  <>
                    <Circle className="h-4 w-4" />
                    Mark Watched
                  </>
                )}
              </button>

              <button
                type="button"
                onClick={() => onRemoveMovie(movie.id)}
                title="Remove from watchlist"
                className="inline-flex items-center gap-1 rounded-xl border border-white/10 bg-white/5 p-2 text-slate-400 transition hover:border-rose-500/40 hover:bg-rose-500/15 hover:text-rose-300"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          </div>

          {movie.overview && (
            <p className="mt-3 line-clamp-2 text-xs leading-relaxed text-slate-400">
              {movie.overview}
            </p>
          )}

          {movie.llm_reason && (
            <p className="mt-2 text-xs italic text-amber-200/80">
              “{movie.llm_reason}”
            </p>
          )}
        </div>

        <div className="mt-4 flex flex-col gap-3 border-t border-white/10 pt-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-3">
            <span className="text-xs font-medium text-slate-400">
              Your rating:
            </span>
            <StarRating
              value={movie.user_rating}
              onChange={(rating) => onRateMovie(movie.id, rating)}
            />
          </div>

          <div className="flex items-center gap-2">
            {isEditingNote ? (
              <div className="flex items-center gap-2">
                <input
                  type="text"
                  value={noteDraft}
                  onChange={(e) => setNoteDraft(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') commitNote();
                    if (e.key === 'Escape') setIsEditingNote(false);
                  }}
                  placeholder="Add a quick thought..."
                  className="w-52 rounded-lg border border-amber-400/40 bg-slate-950 px-2.5 py-1 text-xs text-white focus:outline-none"
                  autoFocus
                />
                <button
                  type="button"
                  onClick={commitNote}
                  className="rounded-lg bg-amber-500 px-2.5 py-1 text-xs font-semibold text-slate-950 hover:bg-amber-400"
                >
                  Save
                </button>
                <button
                  type="button"
                  onClick={() => setIsEditingNote(false)}
                  className="text-xs text-slate-400 hover:text-white"
                >
                  Cancel
                </button>
              </div>
            ) : (
              <button
                type="button"
                onClick={startEditingNote}
                className="inline-flex items-center gap-1.5 rounded-lg px-2 py-1 text-xs text-slate-400 transition hover:bg-white/5 hover:text-slate-200"
              >
                <StickyNote className="h-3.5 w-3.5 text-amber-400/80" />
                {movie.user_notes ? (
                  <span className="max-w-xs truncate text-slate-300">
                    {movie.user_notes}
                  </span>
                ) : (
                  <span>Add note</span>
                )}
              </button>
            )}
          </div>
        </div>
      </div>
    </article>
  );
}
