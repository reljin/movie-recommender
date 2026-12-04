import { useState } from 'react';
import { Film } from 'lucide-react';

const PALETTES = [
  'from-amber-950 via-slate-900 to-rose-950',
  'from-indigo-950 via-slate-900 to-cyan-950',
  'from-emerald-950 via-slate-900 to-teal-950',
  'from-purple-950 via-slate-900 to-fuchsia-950',
  'from-sky-950 via-slate-900 to-indigo-950',
  'from-orange-950 via-stone-900 to-amber-950',
];

function hashTitle(title = '') {
  let hash = 0;
  for (let i = 0; i < title.length; i += 1) {
    hash = (hash * 31 + title.charCodeAt(i)) >>> 0;
  }
  return hash;
}

export default function MoviePoster({
  title,
  releaseYear,
  posterUrl,
  genres = [],
  className = '',
}) {
  const [imgFailed, setImgFailed] = useState(false);

  if (posterUrl && !imgFailed) {
    return (
      <div className={`relative overflow-hidden bg-slate-900 ${className}`}>
        <img
          src={posterUrl}
          alt={`${title} poster`}
          className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-105"
          loading="lazy"
          onError={() => setImgFailed(true)}
        />
      </div>
    );
  }

  const palette = PALETTES[hashTitle(title) % PALETTES.length];
  const primaryGenre = genres?.[0] || 'Cinema';

  return (
    <div
      className={`relative flex flex-col justify-between overflow-hidden bg-gradient-to-br ${palette} p-4 text-left ${className}`}
    >
      <div className="pointer-events-none absolute -right-8 -top-8 h-32 w-32 rounded-full border border-white/10 bg-white/5 blur-sm" />
      <div className="pointer-events-none absolute -bottom-10 -left-6 h-36 w-36 rounded-full border border-amber-400/15 bg-amber-400/5" />

      {/* Keep top-right corner clear so overlaid rating badges never collide */}
      <div className="relative z-10 flex items-center pr-16">
        <span className="inline-flex max-w-full items-center gap-1 truncate rounded-full border border-white/15 bg-black/35 px-2.5 py-0.5 text-[11px] font-medium tracking-wide text-slate-200 uppercase backdrop-blur-sm">
          <Film className="h-3 w-3 shrink-0 text-amber-400" />
          <span className="truncate">{primaryGenre}</span>
        </span>
      </div>

      <div className="relative z-10 my-auto py-3">
        <p className="text-[10px] font-semibold tracking-[0.22em] text-amber-400/80 uppercase">
          Featured Selection
        </p>
        <h4 className="mt-1.5 line-clamp-3 text-lg font-bold leading-snug tracking-tight text-white">
          {title}
        </h4>
      </div>

      <div className="relative z-10 flex items-center justify-between gap-2 border-t border-white/10 pt-2 text-[11px] text-slate-400">
        <span className="truncate">Preview Poster</span>
        {releaseYear && (
          <span className="shrink-0 font-semibold text-amber-300/90">
            {releaseYear}
          </span>
        )}
      </div>
    </div>
  );
}
