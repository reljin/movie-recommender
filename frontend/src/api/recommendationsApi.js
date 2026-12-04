import { request } from './httpClient';

export function generateRecommendations({
  prompt,
  count = 6,
  excludeWatchlist = false,
}) {
  return request('/api/recommendations', {
    method: 'POST',
    body: JSON.stringify({
      prompt,
      count,
      exclude_watchlist: excludeWatchlist,
    }),
  });
}

export function fetchWatchedRecommendationsScaffold() {
  return request('/api/recommendations/from-watched');
}
