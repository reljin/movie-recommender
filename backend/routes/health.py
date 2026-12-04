from flask import Blueprint, jsonify

from config import Config
from db.database import check_db_health
from dtos import HealthResponseDTO

health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.get("/health")
def get_health():
    db_ok, db_error = check_db_health()
    dto = HealthResponseDTO(
        status="ok" if db_ok else "degraded",
        database={
            "connected": db_ok,
            "server": Config.DB_SERVER,
            "database": Config.DB_NAME,
            "error": db_error,
        },
        integrations={
            "anthropic": {
                "mode": "anthropic" if Config.is_anthropic_configured() else "mock",
                "model": Config.ANTHROPIC_MODEL
                if Config.is_anthropic_configured()
                else "mock-mood-engine",
                "configured": Config.is_anthropic_configured(),
            },
            "tmdb": {
                "mode": "tmdb" if Config.is_tmdb_configured() else "mock",
                "configured": Config.is_tmdb_configured(),
            },
        },
    )
    return jsonify(dto.to_dict()), (200 if db_ok else 503)
