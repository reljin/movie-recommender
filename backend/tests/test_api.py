import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import create_app  # noqa: E402
from extensions import db  # noqa: E402
from models import WatchlistMovie  # noqa: E402


@pytest.fixture()
def app():
    flask_app = create_app(initialize_database=True)
    flask_app.config["TESTING"] = True
    return flask_app


@pytest.fixture()
def client(app):
    with app.test_client() as test_client:
        yield test_client


def test_health_endpoint(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "ok"
    assert data["database"]["connected"] is True
    assert data["integrations"]["anthropic"]["mode"] in {"anthropic", "mock"}
    assert data["integrations"]["tmdb"]["mode"] in {"tmdb", "mock"}


def test_recommendations_mock_flow(client):
    resp = client.post(
        "/api/recommendations",
        json={"prompt": "cozy rainy day mystery with clever twists", "count": 4},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["llm_mode"] in {"anthropic", "mock"}
    assert data["tmdb_mode"] in {"tmdb", "mock"}
    assert len(data["recommendations"]) == 4
    first = data["recommendations"][0]
    assert first["title"]
    assert first["llm_reason"]
    assert isinstance(first["genres"], list)


def test_recommendations_rejects_empty_prompt(client):
    resp = client.post("/api/recommendations", json={"prompt": "   "})
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_watchlist_crud_lifecycle(app, client):
    created_id = None
    try:
        # Create
        create_resp = client.post(
            "/api/watchlist",
            json={
                "tmdb_id": 99999901,
                "title": "Integration Test Cinema",
                "release_year": 2024,
                "overview": "Temporary test film record.",
                "genres": ["Mystery", "Drama"],
                "runtime_minutes": 112,
                "tmdb_rating": 8.1,
                "llm_reason": "Matches test mood.",
                "mood_prompt": "test mood",
            },
        )
        assert create_resp.status_code == 201
        item = create_resp.get_json()["item"]
        created_id = item["id"]
        assert item["title"] == "Integration Test Cinema"
        assert item["is_watched"] is False
        assert item["user_rating"] is None

        # Duplicate tmdb_id blocked with 409
        dup_resp = client.post(
            "/api/watchlist",
            json={"tmdb_id": 99999901, "title": "Integration Test Cinema"},
        )
        assert dup_resp.status_code == 409

        # Invalid rating rejected via DTO validation
        bad_patch = client.patch(f"/api/watchlist/{created_id}", json={"user_rating": 7})
        assert bad_patch.status_code == 400

        # Empty PATCH payload rejected via DTO validation
        empty_patch = client.patch(f"/api/watchlist/{created_id}", json={})
        assert empty_patch.status_code == 400

        # Mark watched and rate 5 stars
        patch_resp = client.patch(
            f"/api/watchlist/{created_id}",
            json={"is_watched": True, "user_rating": 5, "user_notes": "Loved the ending"},
        )
        assert patch_resp.status_code == 200
        updated = patch_resp.get_json()["item"]
        assert updated["is_watched"] is True
        assert updated["watched_at"] is not None
        assert updated["user_rating"] == 5
        assert updated["user_notes"] == "Loved the ending"

        # Clear rating explicitly with null
        clear_resp = client.patch(
            f"/api/watchlist/{created_id}",
            json={"user_rating": None},
        )
        assert clear_resp.status_code == 200
        assert clear_resp.get_json()["item"]["user_rating"] is None

        # List watched filter includes our item
        list_resp = client.get("/api/watchlist?status=watched&search=Integration+Test")
        assert list_resp.status_code == 200
        listed = list_resp.get_json()
        assert any(m["id"] == created_id for m in listed["items"])

        # Watched-based recommendation scaffold reflects watched history
        scaffold_resp = client.get("/api/recommendations/from-watched")
        assert scaffold_resp.status_code == 200
        scaffold_data = scaffold_resp.get_json()
        assert scaffold_data["status"] == "coming_soon"
        assert scaffold_data["watched_count"] >= 1

        # Delete
        del_resp = client.delete(f"/api/watchlist/{created_id}")
        assert del_resp.status_code == 200
        assert del_resp.get_json()["deleted"] is True

        # Deleting again returns 404
        missing_del = client.delete(f"/api/watchlist/{created_id}")
        assert missing_del.status_code == 404
        created_id = None
    finally:
        if created_id is not None:
            with app.app_context():
                record = db.session.get(WatchlistMovie, created_id)
                if record:
                    db.session.delete(record)
                    db.session.commit()
