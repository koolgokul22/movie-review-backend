# Movie Reviews Backend

A REST API for movie reviews, built with **FastAPI** and **SQLModel**. It handles create, read, update (full and partial) and delete, checks every request, and returns every error in one JSON shape. Routes, business rules and database access each sit in their own layer, and 109 tests cover all three.

[![CI](https://github.com/koolgokul22/movie-review-backend/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/koolgokul22/movie-review-backend/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.168-009688?logo=fastapi&logoColor=white)
![SQLModel](https://img.shields.io/badge/SQLModel-SQLite-003B57?logo=sqlite&logoColor=white)
![Ruff](https://img.shields.io/badge/lint-ruff-D7FF64)

**Live demo:** [API docs](https://movie-review-backend-5zfj.onrender.com/docs). It runs on a free server, so the first request can take about a minute, and saved reviews are reset when the server sleeps.

## Highlights

- **Layered design:** routes stay thin. A service holds the rules, a repository runs the queries, and FastAPI dependencies wire them together for each request.
- **PUT and PATCH done properly:** PUT replaces the whole review. PATCH changes only the fields you send, rejects an explicit `null`, and saves nothing when the body is empty.
- **Validation:** titles are 1 to 255 characters, ratings 1 to 5, comments 5 to 500 characters, and language is one of 18: English, Tamil, Hindi, Telugu, Malayalam, Kannada, Bengali, Marathi, Punjabi, Spanish, French, German, Italian, Portuguese, Russian, Mandarin, Japanese and Korean.
- **One error format:** every error, from a missing review to an unexpected crash, comes back as `{"error": {"code", "message", "details"}}`.
- **Paging and filters:** list reviews by language, minimum rating or title, a page at a time.
- **Safe logging:** the app uses `logging`, and SQL parameter values are hidden.
- **Audit fields:** each review records when it was created and changed, and by which user.
- **Settings from the environment:** read with pydantic-settings from environment variables or a `.env` file. The database URL is kept as a secret value.

## Endpoints

All routes are under `/api/v1`. Interactive docs are at `/docs` (Swagger UI) and `/redoc`, and `/` redirects to `/docs`.

| Method | Path | What it does | Success |
|---|---|---|---|
| GET | `/health` | Reports that the service is up | 200 |
| GET | `/reviews/` | Lists reviews, one page at a time | 200 |
| GET | `/reviews/{review_id}` | Returns one review | 200 |
| POST | `/reviews/` | Creates a review | 201 |
| PUT | `/reviews/{review_id}` | Replaces every field of a review | 200 |
| PATCH | `/reviews/{review_id}` | Changes only the fields sent | 200 |
| DELETE | `/reviews/{review_id}` | Deletes a review | 204 |

`GET /reviews/` accepts these query parameters:

| Parameter | Meaning | Default |
|---|---|---|
| `limit` | Reviews per page, 1 to 100 | 20 |
| `offset` | Reviews to skip | 0 |
| `language` | One of the 18 supported languages | any |
| `min_rating` | Lowest rating to include, 1 to 5 | any |
| `search` | Text to find in the title, ignoring case | any |

A missing review returns 404 with the code `REVIEW_NOT_FOUND`, and a bad body returns 422 with `VALIDATION_ERRORS` and one entry per field.

```bash
curl -X POST http://127.0.0.1:8000/api/v1/reviews/ \
  -H "Content-Type: application/json" \
  -d '{"movie_title": "Dune", "language": "English", "ratings": 5, "comments": "Great movie overall"}'
```

```json
{
  "movie_title": "Dune",
  "language": "English",
  "ratings": 5,
  "comments": "Great movie overall",
  "review_id": 1,
  "created_at": "2026-12-25T17:27:12.909638Z",
  "updated_at": "2026-12-25T17:27:12.909665Z",
  "created_by": 1,
  "updated_by": null
}
```

---

## For developers

### Architecture

```mermaid
flowchart LR
    C[Client] -->|HTTP JSON| R["Routes<br/>routes/reviews.py"]
    R -->|Pydantic schemas| S["ReviewService<br/>services/reviews.py"]
    S --> P["ReviewRepository<br/>repositories/review.py"]
    P -->|SQLModel session| DB[(SQLite)]
    S -. raises ReviewNotFound .-> H["Exception handlers<br/>core/exception_handlers.py"]
    H -->|error JSON| C
```

`routes/deps.py` builds the chain for each request: database session, then repository, then service. Request and response shapes live in `schemas/`, separate from the table models in `models/`.

### Run it locally

Uses Python 3.13, the version CI runs. The code itself needs 3.11 or newer.

```bash
python -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                # DB_URL, SERVICE_ENV, SERVICE_NAME
python -m scripts.seed_users        # optional: 25 sample users
uvicorn main:app --reload
```

With the server running, `python -m scripts.seed_reviews http://127.0.0.1:8000` adds 50 sample reviews.

If you have a `reviews.db` from an earlier version, delete it first. It has no `language` column.

| Variable | Purpose |
|---|---|
| `DB_URL` | Database connection string |
| `SERVICE_ENV` | SQL statements are logged only when this is `DEV`. Other values, such as `UAT` or `PROD`, keep logging off |
| `SERVICE_NAME` | Title shown in the API docs |
| `SEED_DEMO_DATA` | `true` loads 50 sample reviews at startup when there are none. Off by default |

On startup the app creates the tables and, if there are no users, a default user that new reviews belong to. Open http://127.0.0.1:8000/docs to try the API.

### Tests and lint

```bash
python -m pytest  # 109 tests
ruff check .
ruff format --check .
```

| Layer | Folder | Tests | What they check |
|---|---|---|---|
| Unit | `tests/unit` | 47 | Schema limits, settings, logging safety, and the service's rules with a mocked repository |
| Integration | `tests/integration` | 10 | Repository queries, foreign keys and startup data on a real SQLite file |
| API | `tests/api` | 52 | HTTP status codes and bodies, filters, the error format, and the seed script |

Each test gets its own temporary SQLite file, so your local database is never touched. GitHub Actions runs the lint and the tests on every push and pull request.

### Project structure

```text
main.py                   app, metadata, routers, startup
core/                     settings, database engine, exception handlers
models/                   table models: Review, User, shared audit fields
schemas/                  request and response shapes
repositories/             database queries
services/                 business rules and service errors
routes/                   endpoints and dependency wiring
scripts/                  sample users and sample reviews
tests/                    unit, integration and API tests
```

### Roadmap

- [ ] Sign-in, so reviews record the real user. Every review is saved as user 1 for now.
- [ ] Endpoints for users
- [ ] Database migrations instead of creating tables on startup

## License

Released under the [WTFPL](LICENSE), a very permissive license.
