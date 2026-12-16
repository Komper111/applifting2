# Backend

The weather API and the weather assistant, built with FastAPI, SQLite and the OpenAI API.

## Running it

Configuration comes from the environment or `.env` (see `.env.example`). `OPENWEATHER_API_KEY` is required; without `OPENAI_API_KEY` the API runs and `/chat` answers 503. Copy the example file and fill it in:

```bash
cp .env.example .env
```

With [uv](https://docs.astral.sh/uv/), which installs Python 3.12 for you:

```bash
uv sync
uv run uvicorn weather_api.main:app --reload
uv run pytest
```

Or with Docker:

```bash
docker compose up --build
docker compose run --rm api pytest
```

The API runs on http://localhost:8000 and its interactive docs on http://localhost:8000/docs.

## Endpoints

| Endpoint                                   | What it does                            |
| ------------------------------------------ | --------------------------------------- |
| `GET /weather?city=Prague,CZ&units=metric` | Current weather for a city              |
| `GET /cities`                              | Saved cities with their current weather |
| `POST /cities`                             | Save a city                             |
| `DELETE /cities/{id}` (`Authorization: Bearer <ADMIN_TOKEN>`) | Remove a saved city    |
| `POST /chat` (`{"messages": [...]}`)        | Answer a conversation with the weather assistant (read-only tools) |
| `GET /chat/suggestions`                    | Questions worth asking the assistant, written by the model from the saved cities' current weather (a new model call each time) |
| `GET /health`                              | Health check                            |
