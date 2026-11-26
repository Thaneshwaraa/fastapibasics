from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.database.connection import Base, engine
from app.models import game, user
from app.routes.auth_routes import router as auth_router
from app.routes.game_routes import router as game_router
from app.middleware.logging_middleware import log_requests

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield
    # shutdown: close all pooled database connections
    engine.dispose()


app = FastAPI(
    lifespan=lifespan,
    title="GameStats API",
    description="Gaming library and statistics API",
    version="1.0.0",
)

app.middleware("http")(log_requests)
app.include_router(auth_router)
app.include_router(game_router)


@app.get("/")
def home():
    return {"message": "Welcome to GameStats API 🎮", "status": "Running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


STATIC_DIR = Path(__file__).parent / "static"


@app.get("/app", include_in_schema=False)
def frontend():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/login", include_in_schema=False)
def login_page():
    return FileResponse(STATIC_DIR / "login.html")
