from flask import Flask, jsonify
from sqlalchemy.exc import SQLAlchemyError

from config import Config
from db.database import init_db
from dtos import ConflictError, DTOValidationError, NotFoundError
from extensions import cors, db
from routes.health import health_bp
from routes.recommendations import recommendations_bp
from routes.watchlist import watchlist_bp


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(DTOValidationError)
    def handle_validation_error(err: DTOValidationError):
        return jsonify({"error": err.message}), err.status_code

    @app.errorhandler(ConflictError)
    def handle_conflict_error(err: ConflictError):
        payload = {"error": err.message}
        if err.item is not None:
            payload["item"] = err.item
        return jsonify(payload), err.status_code

    @app.errorhandler(NotFoundError)
    def handle_not_found_error(err: NotFoundError):
        return jsonify({"error": err.message}), err.status_code

    @app.errorhandler(SQLAlchemyError)
    def handle_sqlalchemy_error(err: SQLAlchemyError):
        db.session.rollback()
        return jsonify({"error": "A database error occurred."}), 500


def create_app(
    initialize_database: bool = True,
    config_overrides: dict | None = None,
) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_overrides:
        app.config.update(config_overrides)

    db.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    if initialize_database:
        init_db(app)

    _register_error_handlers(app)

    app.register_blueprint(health_bp)
    app.register_blueprint(recommendations_bp)
    app.register_blueprint(watchlist_bp)

    return app


if __name__ == "__main__":
    application = create_app(initialize_database=True)
    application.run(
        host="0.0.0.0",
        port=Config.FLASK_PORT,
        debug=(Config.FLASK_ENV == "development"),
    )
