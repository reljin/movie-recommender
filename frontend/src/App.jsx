import { useCallback, useEffect, useMemo, useState } from 'react';
import { Route, Routes } from 'react-router-dom';
import { fetchHealth } from './api/healthApi';
import { generateRecommendations } from './api/recommendationsApi';
import {
  addMovieToWatchlist,
  deleteWatchlistMovie,
  fetchWatchlist,
  updateWatchlistMovie,
} from './api/watchlistApi';
import Toast from './components/common/Toast';
import Navbar from './components/layout/Navbar';
import DiscoverPage from './pages/DiscoverPage';
import ForYouPage from './pages/ForYouPage';
import WatchlistPage from './pages/WatchlistPage';
import { buildWatchlistLookup } from './utils/movieKeys';

export default function App() {
  const [health, setHealth] = useState(null);
  const [toast, setToast] = useState(null);

  // Discover state
  const [prompt, setPrompt] = useState('');
  const [count, setCount] = useState(6);
  const [excludeWatchlist, setExcludeWatchlist] = useState(false);
  const [recommendations, setRecommendations] = useState([]);
  const [recMeta, setRecMeta] = useState(null);
  const [recLoading, setRecLoading] = useState(false);
  const [recError, setRecError] = useState('');
  const [savingKeys, setSavingKeys] = useState({});

  // Watchlist state
  const [watchlistAll, setWatchlistAll] = useState([]);
  const [watchlistItems, setWatchlistItems] = useState([]);
  const [watchlistStats, setWatchlistStats] = useState({
    total: 0,
    to_watch: 0,
    watched: 0,
    rated_count: 0,
    average_rating: null,
  });
  const [watchlistLoading, setWatchlistLoading] = useState(true);
  const [filterStatus, setFilterStatus] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [sortBy, setSortBy] = useState('newest');

  const showToast = useCallback((message, tone = 'success') => {
    setToast({ message, tone });
    setTimeout(() => {
      setToast((current) => (current?.message === message ? null : current));
    }, 3200);
  }, []);

  const refreshWatchlist = useCallback(async () => {
    try {
      const [filteredRes, allRes] = await Promise.all([
        fetchWatchlist({
          status: filterStatus,
          search: searchQuery,
          sort: sortBy,
        }),
        fetchWatchlist({ status: 'all' }),
      ]);
      setWatchlistItems(filteredRes.items || []);
      setWatchlistStats(filteredRes.stats || {});
      setWatchlistAll(allRes.items || []);
    } catch (err) {
      showToast(err.message || 'Failed to load watchlist.', 'error');
    } finally {
      setWatchlistLoading(false);
    }
  }, [filterStatus, searchQuery, sortBy, showToast]);

  useEffect(() => {
    let active = true;
    fetchHealth()
      .then((res) => {
        if (active) setHealth(res);
      })
      .catch(() => {
        if (active) setHealth(null);
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    let active = true;
    Promise.all([
      fetchWatchlist({
        status: filterStatus,
        search: searchQuery,
        sort: sortBy,
      }),
      fetchWatchlist({ status: 'all' }),
    ])
      .then(([filteredRes, allRes]) => {
        if (!active) return;
        setWatchlistItems(filteredRes.items || []);
        setWatchlistStats(filteredRes.stats || {});
        setWatchlistAll(allRes.items || []);
      })
      .catch((err) => {
        if (active) showToast(err.message || 'Failed to load watchlist.', 'error');
      })
      .finally(() => {
        if (active) setWatchlistLoading(false);
      });
    return () => {
      active = false;
    };
  }, [filterStatus, searchQuery, sortBy, showToast]);

  const watchlistLookup = useMemo(
    () => buildWatchlistLookup(watchlistAll),
    [watchlistAll]
  );

  const handleSearch = async (queryPrompt) => {
    setRecLoading(true);
    setRecError('');
    try {
      const data = await generateRecommendations({
        prompt: queryPrompt,
        count,
        excludeWatchlist,
      });
      setRecommendations(data.recommendations || []);
      setRecMeta({
        prompt: data.prompt,
        llm_mode: data.llm_mode,
        tmdb_mode: data.tmdb_mode,
        model: data.model,
      });
    } catch (err) {
      setRecError(err.message || 'Could not fetch recommendations.');
    } finally {
      setRecLoading(false);
    }
  };

  const handleSaveMovie = async (movie, movieKey) => {
    setSavingKeys((prev) => ({ ...prev, [movieKey]: true }));
    try {
      const res = await addMovieToWatchlist({
        tmdb_id: movie.tmdb_id,
        title: movie.title,
        release_year: movie.release_year,
        poster_url: movie.poster_url,
        backdrop_url: movie.backdrop_url,
        overview: movie.overview,
        genres: movie.genres,
        runtime_minutes: movie.runtime_minutes,
        tmdb_rating: movie.tmdb_rating,
        llm_reason: movie.llm_reason,
        mood_prompt: recMeta?.prompt || prompt,
      });
      if (res.item) {
        await refreshWatchlist();
        showToast(`Saved "${movie.title}" to your watchlist.`);
      }
    } catch (err) {
      if (err.status === 409) {
        await refreshWatchlist();
        showToast(`"${movie.title}" is already in your watchlist.`, 'info');
      } else {
        showToast(err.message || 'Could not save movie.', 'error');
      }
    } finally {
      setSavingKeys((prev) => ({ ...prev, [movieKey]: false }));
    }
  };

  const handleToggleWatched = async (movie) => {
    try {
      const nextWatched = !movie.is_watched;
      await updateWatchlistMovie(movie.id, { is_watched: nextWatched });
      await refreshWatchlist();
      showToast(
        nextWatched
          ? `Marked "${movie.title}" as watched.`
          : `Moved "${movie.title}" back to To Watch.`
      );
    } catch (err) {
      showToast(err.message || 'Failed to update watched status.', 'error');
    }
  };

  const handleRateMovie = async (movieId, rating) => {
    try {
      await updateWatchlistMovie(movieId, { user_rating: rating });
      await refreshWatchlist();
      showToast(rating ? `Saved ${rating}/5 rating.` : 'Rating cleared.');
    } catch (err) {
      showToast(err.message || 'Failed to save rating.', 'error');
    }
  };

  const handleSaveNotes = async (movieId, notes) => {
    try {
      await updateWatchlistMovie(movieId, { user_notes: notes });
      await refreshWatchlist();
      showToast('Note saved.');
    } catch (err) {
      showToast(err.message || 'Failed to save note.', 'error');
    }
  };

  const handleRemoveMovie = async (movieId) => {
    try {
      await deleteWatchlistMovie(movieId);
      await refreshWatchlist();
      showToast('Removed from watchlist.');
    } catch (err) {
      showToast(err.message || 'Failed to remove movie.', 'error');
    }
  };

  return (
    <div className="min-h-screen">
      <Navbar watchlistCount={watchlistStats.total ?? 0} health={health} />

      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6">
        <Routes>
          <Route
            path="/"
            element={
              <DiscoverPage
                prompt={prompt}
                setPrompt={setPrompt}
                recommendations={recommendations}
                meta={recMeta}
                loading={recLoading}
                error={recError}
                excludeWatchlist={excludeWatchlist}
                setExcludeWatchlist={setExcludeWatchlist}
                count={count}
                setCount={setCount}
                onSearch={handleSearch}
                onSaveMovie={handleSaveMovie}
                savingKeys={savingKeys}
                watchlistLookup={watchlistLookup}
              />
            }
          />
          <Route
            path="/watchlist"
            element={
              <WatchlistPage
                items={watchlistItems}
                stats={watchlistStats}
                loading={watchlistLoading}
                filterStatus={filterStatus}
                setFilterStatus={setFilterStatus}
                searchQuery={searchQuery}
                setSearchQuery={setSearchQuery}
                sortBy={sortBy}
                setSortBy={setSortBy}
                onToggleWatched={handleToggleWatched}
                onRateMovie={handleRateMovie}
                onSaveNotes={handleSaveNotes}
                onRemoveMovie={handleRemoveMovie}
              />
            }
          />
          <Route path="/for-you" element={<ForYouPage />} />
        </Routes>
      </main>

      <Toast toast={toast} />
    </div>
  );
}
