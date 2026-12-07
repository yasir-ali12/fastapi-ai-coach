# AI Engineering Coach (Full-Stack FastAPI App)

A full-stack AI coaching application demonstrating end-to-end backend, API, database, and frontend integration.

## Architecture Flow
`Frontend (HTML/Tailwind/JS Fetch)` -> `FastAPI REST API (CORS + Pydantic)` -> `Groq LLM API (httpx)` + `SQLite (SQLModel)`

## Features
- `POST /ai-coach`: Validates input via Pydantic, calls Groq LLM API securely using `.env`, and saves responses to SQLite.
- `GET /history`: Fetches saved Q&A history from the database.
- `DELETE /history/{id}`: Deletes a specific record with proper `404` handling.

## Local Setup
1. Create virtual environment: `python -m venv venv` and activate it.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your `GROQ_API_KEY`.
4. Run server: `fastapi dev main.py`
5. Open `index.html` in your browser.