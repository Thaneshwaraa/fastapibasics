from sqlalchemy import Column, Float, ForeignKey, Integer, Numeric, String

from app.database.connection import Base


class Game(Base):
    __tablename__ = "games"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    genre = Column(String(100), nullable=False, index=True)
    platform = Column(String(100), nullable=False, index=True)
    status = Column(String(50), nullable=False, default="backlog", index=True)
    rating = Column(Float, nullable=True)
    hours_played = Column(Float, nullable=False, default=0)
    price = Column(Numeric(10, 2), nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
