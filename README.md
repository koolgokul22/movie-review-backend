# Movie Reviews Backend

A REST API for movie reviews, built with **FastAPI** and **SQLModel**. It handles create, read, update (full and partial) and delete, checks every request, and returns every error in one JSON shape. Routes, business rules and database access each sit in their own layer, and 69 tests cover all three.

[![CI](https://github.com/koolgokul22/movie-review-backend/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/koolgokul22/movie-review-backend/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.168-009688?logo=fastapi&logoColor=white)
![SQLModel](https://img.shields.io/badge/SQLModel-SQLite-003B57?logo=sqlite&logoColor=white)
![Ruff](https://img.shields.io/badge/lint-ruff-D7FF64)

## Highlights

- **Layered design:** routes stay thin. A service holds the rules, a repository runs the queries, and FastAPI dependencies wire them together for each request.
- **PUT and PATCH done properly:** PUT replaces the whole review. PATCH changes only the fields you send, rejects an explicit `null`, and saves nothing when the body is empty.
- **Validation:** titles are 1 to 255 characters, ratings 1 to 5, comments 5 to 500 characters.
- **One error format:** every error, from a missing review to an unexpected crash, comes back as `{"error": {"code", "message", "details"}}`.
- **Audit fields:** each review records when it was created and changed, and by which user.
- **Settings from the environment:** read with pydantic-settings from environment variables or a `.env` file. The database URL is kept as a secret value.

## Endpoints

All routes are under `/api/v1`. Interactive docs are at `/docs` (Swagger UI) and `/redoc`, and `/` redirects to `/docs`.

| Method | Path | What it does | Success |
|---|---|---|---|
| GET | `/health` | Reports that the service is up | 200 |
| GET | `/reviews/` | Lists every review | 200 |
| GET | `/reviews/{review_id}` | Returns one review | 200 |
| POST | `/reviews/` | Creates a review | 201 |
| PUT | `/reviews/{review_id}` | Replaces every field of a review | 200 |
| PATCH | `/reviews/{review_id}` | Changes only the fields sent | 200 |
| DELETE | `/reviews/{review_id}` | Deletes a review | 204 |

A missing review returns 404 with the code `REVIEW_NOT_FOUND`, and a bad body returns 422 with `VALIDATION_ERRORS` and one entry per field.

```bash
curl -X POST http://127.0.0.1:8000/api/v1/reviews/ \
  -H "Content-Type: application/json" \
  -d '{"movie_title": "Dune", "ratings": 5, "comments": "Great movie overall"}'
```

```json
{
  "movie_title": "Dune",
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

| Variable | Purpose |
|---|---|
| `DB_URL` | Database connection string |
| `SERVICE_ENV` | SQL statements are logged only when this is `DEV`. Other values, such as `UAT` or `PROD`, keep logging off |
| `SERVICE_NAME` | Title shown in the API docs |

The tables are created on startup. Open http://127.0.0.1:8000/docs to try the API.

### Tests and lint

```bash
python -m pytest  # 69 tests
ruff check .
ruff format --check .
```

| Layer | Folder | Tests | What they check |
|---|---|---|---|
| Unit | `tests/unit` | 46 | Schema limits, settings, and the service's rules with a mocked repository |
| Integration | `tests/integration` | 5 | Repository queries against a real SQLite file |
| API | `tests/api` | 18 | HTTP status codes and bodies, including the error format |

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
scripts/seed_users.py     adds 25 sample users
tests/                    unit, integration and API tests
```

### Roadmap

- [ ] Sign-in, so reviews record the real user. Every review is saved as user 1 for now.
- [ ] Endpoints for users
- [ ] Paging and filters on the review list
- [ ] Database migrations instead of creating tables on startup

## License

Released under the [WTFPL](LICENSE), a very permissive license.
