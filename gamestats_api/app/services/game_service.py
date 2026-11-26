from typing import Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.game import Game
from app.schemas.game import GameCreate, GamePatch, GameUpdate


def _owned(db: Session, owner_id: int):
    """Base query: only the given user's games."""
    return db.query(Game).filter(Game.owner_id == owner_id)


def get_game_or_404(db: Session, game_id: int, owner_id: int) -> Game:
    game = _owned(db, owner_id).filter(Game.id == game_id).first()
    if game is None:
        raise HTTPException(status_code=404, detail="Game not found")
    return game


def create_game(db: Session, data: GameCreate, owner_id: int) -> Game:
    game = Game(**data.model_dump(), owner_id=owner_id)
    db.add(game)
    db.commit()
    db.refresh(game)
    return game


def get_games(db: Session, owner_id: int, skip: int = 0, limit: int = 10):
    return _owned(db, owner_id).order_by(Game.id).offset(skip).limit(limit).all()


def search_games(db: Session, title: str, owner_id: int):
    return _owned(db, owner_id).filter(Game.title.ilike(f"%{title}%")).all()


def filter_games(
    db: Session,
    genre: Optional[str],
    platform: Optional[str],
    status: Optional[str],
    owner_id: int,
):
    query = _owned(db, owner_id)
    if genre:
        query = query.filter(Game.genre == genre)
    if platform:
        query = query.filter(Game.platform == platform)
    if status:
        query = query.filter(Game.status == status)
    return query.all()


def update_game(db: Session, game_id: int, data: GameUpdate, owner_id: int) -> Game:
    game = get_game_or_404(db, game_id, owner_id)
    for key, value in data.model_dump().items():
        setattr(game, key, value)
    db.commit()
    db.refresh(game)
    return game


def patch_game(db: Session, game_id: int, data: GamePatch, owner_id: int) -> Game:
    game = get_game_or_404(db, game_id, owner_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(game, key, value)
    db.commit()
    db.refresh(game)
    return game


def game_exists(db: Session, game_id: int, owner_id: int) -> bool:
    return _owned(db, owner_id).filter(Game.id == game_id).first() is not None


def delete_game(db: Session, game_id: int, owner_id: int) -> None:
    game = get_game_or_404(db, game_id, owner_id)
    db.delete(game)
    db.commit()


def delete_all_games(db: Session, owner_id: int) -> None:
    """Deletes only the current user's games."""
    _owned(db, owner_id).delete()
    db.commit()
