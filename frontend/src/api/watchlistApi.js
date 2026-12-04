import { request } from './httpClient';

export function fetchWatchlist({
  status = 'all',
  search = '',
  sort = 'newest',
} = {}) {
  const params = new URLSearchParams();
  if (status) params.set('status', status);
  if (search) params.set('search', search);
  if (sort) params.set('sort', sort);
  return request(`/api/watchlist?${params.toString()}`);
}

export function addMovieToWatchlist(movie) {
  return request('/api/watchlist', {
    method: 'POST',
    body: JSON.stringify(movie),
  });
}

export function updateWatchlistMovie(id, updates) {
  return request(`/api/watchlist/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(updates),
  });
}

export function deleteWatchlistMovie(id) {
  return request(`/api/watchlist/${id}`, {
    method: 'DELETE',
  });
}
