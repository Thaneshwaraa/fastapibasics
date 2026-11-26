# GameStats

A small project I built to keep track of the games I play. You can add a game, mark it as backlog / playing / completed / dropped, give it a rating, note how many hours you've put in and what you paid for it.

It started as a plain FastAPI + SQLite API. Over time I added a web page for it, a login system, PostgreSQL and database migrations. This file is basically my notes on what's in here and how it got this way.

## What it does

- Add, edit, delete and search games
- Filter by genre, platform or status
- Each game has a title, genre, platform, status, rating (0-10), hours played and price
- Sign up and log in. Every user only sees their own games
- A simple web page so I don't have to use curl all the time

## Built with

- Python 3.12 and FastAPI
- PostgreSQL (through SQLAlchemy)
- Alembic for database migrations
- JWT tokens for login, bcrypt for passwords
- Plain HTML and JavaScript for the front-end, no build step

## How to run it

You need Python and a running PostgreSQL server.

```bash
cd gamestats_api
source venv/bin/activate
pip install -r requirements.txt     # first time only
alembic upgrade head                # creates / updates the tables
uvicorn app.main:app --reload
```

Then open:

- http://localhost:8000/login - sign in or register
- http://localhost:8000/app - the games page (after you log in)
- http://localhost:8000/docs - the auto-generated API docs

Press Ctrl+C to stop. If it says the port is already in use, an old copy is still running. `pkill -f "uvicorn app.main"` stops it.

There's also a shorter version of these steps in `HOW_TO_RUN.txt`.

## Settings (.env)

The app reads its settings from a `.env` file in this folder:

```
DATABASE_URL=postgresql+psycopg2://<user>:<password>@localhost:5432/<database>
JWT_SECRET_KEY=<a long random string>
CORS_ORIGINS=http://localhost:5173
```

- `DATABASE_URL` is where the data lives. If it's missing the code quietly falls back to a local SQLite file, which can be confusing, so keep it set.
- `JWT_SECRET_KEY` signs the login tokens. Don't leave it as the default. You can make one with `python -c "import secrets; print(secrets.token_hex(32))"`.
- `CORS_ORIGINS` is a comma-separated list of other front-ends that are allowed to call the API (see the CORS part below).

Don't commit `.env`. It has the database password in it.

## Setting up the database

I made a separate user and database for the app in pgAdmin. These have to be run one at a time, because pgAdmin wraps several statements in a transaction and `CREATE DATABASE` can't run inside one.

```sql
CREATE USER gamestats WITH PASSWORD 'pick-a-password';
CREATE DATABASE gamestats OWNER gamestats;
```

Then `alembic upgrade head` builds the tables. In pgAdmin the tables are under `gamestats` -> `Schemas` -> `public` -> `Tables`, not under the default `postgres` database.

## Migrations (Alembic)

The tables are managed with Alembic, so I don't edit them by hand.

- `0001` - the tables that already existed before I added Alembic (games, users, refresh_tokens)
- `0002` - adds the `price` column to games
- `0003` - adds `owner_id` to games, so each game belongs to a user

To change the database later: edit the model in `app/models`, then

```bash
alembic revision --autogenerate -m "what changed"
alembic upgrade head
```

`alembic current` tells you which version the database is on, and `alembic downgrade -1` undoes the last one.

The app no longer creates tables when it starts. Migrations do that, so on a fresh database run `alembic upgrade head` first.

## Login

- `POST /auth/register` - create an account (username 3+ characters, password 8+)
- `POST /auth/login` - get an access token and a refresh token
- `POST /auth/refresh` - swap a refresh token for a new pair. Each refresh token only works once
- `POST /auth/logout` - cancels the refresh token

The access token lasts 30 minutes and the refresh token 7 days. The web page handles this on its own: when a token expires it quietly asks for a new one, and sends you back to the login page if that fails. Passwords are stored as bcrypt hashes, never as plain text. The refresh tokens are saved in the database so they can be cancelled.

## Everyone gets their own games

At first all users saw the same list, because nothing linked a game to a person. Now every game has an `owner_id`, and every query filters on the logged-in user. If you ask for somebody else's game you just get a 404. "Delete all" only deletes your own games.

## CORS

The login and games pages are served by the same server as the API, so they don't need CORS at all. It's only there for the case where a separate front-end (like a React app on port 5173) wants to call the API. Only the addresses listed in `CORS_ORIGINS` are allowed.

## Other things in the code

- **Logging middleware** (`app/middleware/logging_middleware.py`) prints one line per request in the terminal, like `POST /auth/login -> 200 (552.1 ms)`.
- **Lifespan** in `main.py` closes the database connections when the app shuts down.
- **Routes** are split into `/games` and `/auth`. The `/games/search` and `/games/filter` routes are declared before `/games/{game_id}`, otherwise FastAPI would treat "search" as a game id.

## Folder layout

```
app/
  main.py              app setup, CORS, page routes
  routes/              game_routes.py, auth_routes.py
  services/            the actual game logic
  models/              database tables
  schemas/             request / response shapes
  dependencies/        database session, "who is logged in"
  middleware/          request logging
  utilis/security.py   password hashing and tokens
  static/              login.html and index.html
alembic/               migrations
reset_password.py      script to set a new password for a user
```

## Forgot a password?

There's no "forgot password" page. From this folder run:

```bash
python reset_password.py <username>
```

It asks for the new password and updates the database. Usernames are case-sensitive.

## Still to do

- Add `price` and per-user filtering to the tests (there aren't any yet)
- A "forgot password" flow that doesn't need me
- Move the tokens out of localStorage in the browser
