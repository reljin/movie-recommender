from flask import Blueprint, jsonify, request

from dtos import WatchlistCreateDTO, WatchlistQueryDTO, WatchlistUpdateDTO
from services.watchlist_service import (
    add_movie_to_watchlist,
    delete_watchlist_movie,
    list_watchlist,
    update_watchlist_movie,
)

watchlist_bp = Blueprint("watchlist", __name__, url_prefix="/api/watchlist")


@watchlist_bp.get("")
def get_watchlist():
    query_dto = WatchlistQueryDTO.from_args(request.args)
    response_dto = list_watchlist(query_dto)
    return jsonify(response_dto.to_dict()), 200


@watchlist_bp.post("")
def add_to_watchlist():
    create_dto = WatchlistCreateDTO.from_dict(request.get_json(silent=True) or {})
    item_dto = add_movie_to_watchlist(create_dto)
    return jsonify({"item": item_dto.to_dict()}), 201


@watchlist_bp.patch("/<int:movie_id>")
def update_watchlist_item(movie_id: int):
    update_dto = WatchlistUpdateDTO.from_dict(request.get_json(silent=True) or {})
    item_dto = update_watchlist_movie(movie_id, update_dto)
    return jsonify({"item": item_dto.to_dict()}), 200


@watchlist_bp.delete("/<int:movie_id>")
def delete_watchlist_item(movie_id: int):
    delete_watchlist_movie(movie_id)
    return jsonify({"deleted": True, "id": movie_id}), 200
