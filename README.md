# Movie Reviews Backend

A small hobby project for learning **FastAPI**. It is a CRUD API (Create, Read, Update, Delete) for movie reviews. Nothing serious, just a playground.

## Run it

```bash
pip install fastapi uvicorn
uvicorn main:app --reload
```

Then open:

- `http://127.0.0.1:8000/docs`: interactive Swagger UI
- `http://127.0.0.1:8000/redoc`: ReDoc, a read-only alternative view
- `http://127.0.0.1:8000/openapi.json`: the raw OpenAPI spec

## What the metadata in `main.py` means

The `FastAPI(...)` call sets the information shown in the docs. Each field is written into the OpenAPI spec (`/openapi.json`), and Swagger UI reads it from there.

| Field | What it means | Where you see it |
|---|---|---|
| `title` | The API's name | Top of `/docs` |
| `summary` | A one-line description | Stored in the spec; read by some tools |
| `description` | The full explanation (Markdown allowed) | Shown in `/docs` |
| `version` | The API's release number. Bump it when the API changes in a way clients notice. | Next to the title |
| `contact` | Who to contact about the API | "Contact" section of the docs |
| `terms_of_service` | Link to the rules for using the API | "Terms of service" link |
| `license_info` | The license the code is released under | "License" link |
| `openapi_tags` | Named groups for routes (e.g. `reviews`, `health`) | Sections in `/docs` |
| `lifespan` | Code that runs once at startup (before `yield`) and shutdown (after `yield`) | Not visible in the docs |

## License

This project uses the [WTFPL](LICENSE), the "Do What The F*** You Want To" Public License. It is a real, very permissive license: you can do almost anything you like with the code. It is a joke, but it's still a valid license, so it's a good example for learning how licenses appear in code.

## Terms of service

`https://example.com/terms` is a placeholder. `example.com` is a domain reserved for documentation, so the link goes nowhere. Replace it with a real URL if you ever publish the API.
