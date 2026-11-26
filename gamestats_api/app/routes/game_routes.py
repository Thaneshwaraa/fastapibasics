from typing import List, Optional

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.common import get_db
from app.models.user import User
from app.schemas.game import GameCreate, GamePatch, GameResponse, GameUpdate
from app.services import game_service

router = APIRouter(prefix="/games", tags=["Games"])


@router.post("/", response_model=GameResponse, status_code=status.HTTP_201_CREATED)
def create_game(
    data: GameCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return game_service.create_game(db, data, user.id)


@router.get("/", response_model=List[GameResponse])
def list_games(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return game_service.get_games(db, user.id, skip, limit)


@router.get("/search", response_model=List[GameResponse])
def search_games(
    title: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return game_service.search_games(db, title, user.id)


@router.get("/filter", response_model=List[GameResponse])
def filter_games(
    genre: Optional[str] = None,
    platform: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return game_service.filter_games(db, genre, platform, status, user.id)


@router.get("/{game_id}", response_model=GameResponse)
def get_game(game_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return game_service.get_game_or_404(db, game_id, user.id)


@router.head("/{game_id}")
def check_game(game_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    game_service.get_game_or_404(db, game_id, user.id)
    return Response(status_code=status.HTTP_200_OK)


@router.put("/{game_id}", response_model=GameResponse)
def update_game(
    game_id: int,
    data: GameUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return game_service.update_game(db, game_id, data, user.id)


@router.patch("/{game_id}", response_model=GameResponse)
def patch_game(
    game_id: int,
    data: GamePatch,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return game_service.patch_game(db, game_id, data, user.id)


@router.delete("/{game_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_game(game_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    game_service.delete_game(db, game_id, user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
def delete_all_games(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    game_service.delete_all_games(db, user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
