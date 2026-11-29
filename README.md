# FastAPI bookstore API

[![Tests](https://github.com/avostretsov/fastapi-bookstore-api/actions/workflows/tests.yml/badge.svg)](https://github.com/avostretsov/fastapi-bookstore-api/actions/workflows/tests.yml)

A REST API for a small self-publishing bookstore, built with FastAPI and SQLAlchemy. Authors register, log in,
publish and unpublish their own books; anyone can browse and search the catalogue. The sample data follows a
light Star Wars theme (Wookiee authors, and one user who is not allowed to publish).

## Features

- **JWT authentication:** log in with a username and password and receive a bearer token (OAuth2 password
  flow); passwords are hashed with bcrypt.
- **Users:** register, read and update your own profile with an author pseudonym, delete your account.
- **Books:** publish, update and unpublish your own books. Trying to change or delete someone else's book is
  refused.
- **Catalogue:** list books with filters (title, author, price range), free-text search and paging, or fetch
  one book with its author.
- **Business rule:** a user named Darth Vader cannot register or rename himself into a publisher.
- **Validation** with Pydantic v2 schemas, and interactive docs at `/docs` (Swagger UI) and `/redoc`.

## Endpoints

All under `/api/v1`.

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/auth/login` | – | Get a bearer token |
| POST | `/users` | – | Register |
| GET, PUT, DELETE | `/users/me` | Token | Read, update or delete your account |
| GET, POST | `/users/me/books` | Token | List or publish your books |
| PUT, DELETE | `/users/me/books/{book_id}` | Token | Update or unpublish one of your books |
| GET | `/books` | – | Browse with `title`, `author_id`, `min_price`, `max_price`, `search`, `skip`, `limit` |
| GET | `/books/{book_id}` | – | One book with its author |

## Tests

20 pytest tests, about 81% line coverage, each run against a fresh in-memory SQLite database:

- **API tests** (`tests/api/v1`): login success and failure; registration, duplicates and the Darth Vader
  rule; profile reads and updates; publishing and unpublishing, including trying to delete another user's
  book; listing, filtering, searching and fetching books, including a missing id.
- **End-to-end scenarios** (`tests/e2e`): register then log in, and the full life of a book, written in a
  describe/it style with a small helper in `tests/utils/bdd_style.py`.

## Run it

Needs Python 3.11 or later.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m pytest --cov=app      # tests with coverage
python run.py                   # creates sample data, then serves http://localhost:8002
```

Sample users for trying the API at http://localhost:8002/docs:

| Username | Password | Role |
|---|---|---|
| `chewbacca` | `wookiee123` | author |
| `lohgarra` | `wookieebooks` | admin |
| `lowbacca` | `rwaaaaawr` | author |

Settings come from environment variables: set `SECRET_KEY` to sign tokens with your own key, and
`DATABASE_URL` to use another database (the default is `wookie_books.db` in the project folder).

## Project layout

```
app/
  api/v1/     routes: auth, users, books
  core/       settings and security (JWT, password hashing)
  crud/       database operations
  db/         session and sample data
  models/     SQLAlchemy models
  schemas/    Pydantic request and response models
tests/
  api/v1/     endpoint tests
  e2e/        scenario tests
main.py       FastAPI app
run.py        starts the server
```

## Notes

Built in September 2025 as a take-home exercise. Updated in 2026 so settings no longer depend on one machine,
with CI added. Content negotiation by `Accept` header is stubbed out: responses are JSON.
