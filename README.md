# Immersely

A personal app for learning German from your own sentences: spaced-repetition review, generated reading and dialogue practice, and an ungraded chat.

Stack: React and Vite, FastAPI, PostgreSQL with pgvector, LangChain with Groq.

## Prerequisites

- Conda (Python 3.10)
- Node.js (developed with v26.14.0) and npm
- Docker, for the database
- A Groq API key

## Setup

Database, from the project root:

```bash
docker compose up -d postgres
```

Backend:

```bash
cd backend
conda create -n immersely python=3.10   # first time only
conda activate immersely
pip install -r requirements-dev.txt
cp -n .env.example .env                 # does not overwrite an existing .env
```

Edit `backend/.env`:

- `DATABASE_URL`: `postgresql+asyncpg://immersely:PASSWORD@localhost:5440/immersely_db`, with the password from `docker-compose.yml`
- `JWT_SECRET_KEY`: a long random string, for example from `python -c "import secrets; print(secrets.token_urlsafe(64))"`
- `GROQ_API_KEY`: your key

Then create the tables (still in `backend/`):

```bash
alembic upgrade head
```

Frontend: create `frontend/.env` containing `VITE_API_BASE_URL=http://localhost:8000`, then run `npm install` in `frontend/`.

## Run

Backend, in `backend/` with the conda environment active:

```bash
uvicorn app.main:app --reload
```

Frontend, in `frontend/`:

```bash
npm run dev
```

Open http://localhost:5173. The backend only accepts browser requests from that address.

## Tests

In `backend/`:

```bash
python -m pytest
```

In `frontend/`:

```bash
npm test
```

## Documentation

- [Conversations](docs/conversations.md): levels, ending rule and custom scenarios
