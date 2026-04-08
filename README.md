# Real-Time Chat API (FastAPI)

A beginner-friendly backend portfolio project using FastAPI, WebSockets, JWT auth, PostgreSQL, SQLAlchemy (async), and Alembic migrations.

## Features

- User registration and login
- JWT access tokens
- Authenticated room creation
- WebSocket chat per room
- Persistent messages in PostgreSQL
- Alembic migrations

## Tech Stack

- FastAPI
- SQLAlchemy 2.0 (async)
- PostgreSQL + asyncpg
- Alembic
- python-jose (JWT)
- bcrypt

## Project Structure

- `app/main.py` - app setup, CORS, router registration
- `app/api/` - HTTP and WebSocket endpoints
- `app/core/` - security helpers
- `app/db/` - DB session and models
- `app/services/` - connection manager
- `migrations/` - Alembic config and versions

## Quick Start

1. Create and activate a virtual environment.
2. Install dependencies:
   pip install -r requirements.txt
3. Create `.env` from `.env.example` and adjust values.
4. Run migrations:
   alembic upgrade head
5. Start API:
   uvicorn app.main:app --reload

## API Notes

- Health check: `GET /`
- Register: `POST /auth/register`
- Login token: `POST /auth/token` (OAuth2 form data: `username`, `password`)
- Create room: `POST /chat/rooms` (requires `Authorization: Bearer <token>`)
- WebSocket: `ws://localhost:8000/ws/{room_id}?token=<jwt>`

## Portfolio Tips

- Add automated tests for auth, room creation, and websocket message flow.
- Add message history endpoint and pagination.
- Add Docker Compose for one-command local setup.
