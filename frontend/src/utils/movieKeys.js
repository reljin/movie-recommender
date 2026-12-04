export function makeMovieKey(movie) {
  if (!movie) return '';
  return movie.tmdb_id
    ? `tmdb:${movie.tmdb_id}`
    : `title:${(movie.title || '').trim().toLowerCase()}::${movie.release_year || ''}`;
}

export function buildWatchlistLookup(items = []) {
  const map = new Map();
  for (const item of items) {
    map.set(makeMovieKey(item), item);
  }
  return map;
}
