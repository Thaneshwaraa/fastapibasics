from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class GameBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    genre: str = Field(..., min_length=1, max_length=100)
    platform: str = Field(..., min_length=1, max_length=100)
    status: str = Field("backlog", max_length=50)
    rating: Optional[float] = Field(None, ge=0, le=10)
    hours_played: float = Field(0, ge=0)
    price: Optional[float] = Field(None, ge=0)


class GameCreate(GameBase):
    pass


class GameUpdate(GameBase):
    pass


class GamePatch(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    genre: Optional[str] = Field(None, min_length=1, max_length=100)
    platform: Optional[str] = Field(None, min_length=1, max_length=100)
    status: Optional[str] = Field(None, max_length=50)
    rating: Optional[float] = Field(None, ge=0, le=10)
    hours_played: Optional[float] = Field(None, ge=0)
    price: Optional[float] = Field(None, ge=0)


class GameResponse(GameBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
