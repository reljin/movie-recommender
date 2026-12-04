# CineMood — AI Movie Recommender & Watchlist

Full-stack movie recommendation and watchlist app built with **React + Vite + Tailwind CSS** (`frontend/`) and **Python Flask + Flask-SQLAlchemy + pyodbc + MS SQL Server** (`backend/`).

## Features

- **Mood-Based Recommendations (`/`)**: Describe what you feel like watching; **Anthropic Claude** recommends matching movies, and **TMDb API** enriches each pick with posters, release year, runtime, genres, overview, and ratings.
  - Built-in **mock mode** works immediately out of the box when `ANTHROPIC_API_KEY` or `TMDB_API_KEY` are not yet set in `backend/.env`.
- **Personal Watchlist (`/watchlist`)**: Persisted in **MS SQL Server** via **Flask-SQLAlchemy + pyodbc** (`MovieRecommenderDB.dbo.watchlist_movies`).
  - Save movies from recommendations
  - Filter by *All / To Watch / Watched*, search, and sort
  - Toggle **Watched / Unwatched**
  - Rate movies **1–5 stars** and add personal notes
  - Remove movies from your list
- **Watched-Based Recommendations (`/for-you`)**: Scaffolded **Coming Soon** endpoint (`GET /api/recommendations/from-watched`) and page displaying your watched/rated history stats.

## Project Structure

```text
movie-recommender/
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── extensions.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── db/
│   │   ├── database.py
│   │   └── schema.sql
│   ├── dtos/
│   │   ├── common.py
│   │   ├── health_dto.py
│   │   ├── recommendation_dto.py
│   │   └── watchlist_dto.py
│   ├── models/
│   │   └── watchlist_movie.py
│   ├── routes/
│   │   ├── health.py
│   │   ├── recommendations.py
│   │   └── watchlist.py
│   ├── services/
│   │   ├── llm_service.py
│   │   ├── tmdb_service.py
│   │   └── watchlist_service.py
│   └── tests/
│       └── test_api.py
└── frontend/
    ├── index.html
    ├── vite.config.js
    └── src/
        ├── App.jsx
        ├── main.jsx
        ├── api/
        │   ├── healthApi.js
        │   ├── httpClient.js
        │   ├── recommendationsApi.js
        │   └── watchlistApi.js
        ├── components/
        │   ├── common/
        │   ├── layout/
        │   └── movies/
        ├── pages/
        │   ├── DiscoverPage.jsx
        │   ├── ForYouPage.jsx
        │   └── WatchlistPage.jsx
        └── utils/
            └── movieKeys.js
```

## Setup & Running Locally

### 1. Backend (Flask + Flask-SQLAlchemy + MS SQL Server)

1. Ensure **SQL Server Express** (`localhost\SQLEXPRESS`) and **ODBC Driver 17 for SQL Server** are running. The backend automatically creates `MovieRecommenderDB` and initializes ORM tables on startup.
2. Configure `backend/.env` (copy from `backend/.env.example` if needed) and add your keys when ready:
   ```env
   ANTHROPIC_API_KEY=sk-ant-...
   TMDB_API_KEY=...
   ```
3. Run using the backend virtual environment:
   ```powershell
   cd backend
   .\.venv\Scripts\python.exe app.py
   ```
   Backend runs at `http://localhost:5000`.

### 2. Frontend (React + Vite + Tailwind)

```powershell
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173` (proxying `/api` requests to `http://127.0.0.1:5000`).

### 3. Running Tests

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```
