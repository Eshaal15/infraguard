# InfraGuard: Microservices with Docker Compose

A small microservices project: a **Quotes API** backed by a PostgreSQL database, and a **web** service that shows a random quote and lets users add their own. Everything starts with one command using Docker Compose.

## Architecture

```
 Browser --> web (Flask, :8000) --> quotes-api (Flask, :5000) --> db (Postgres, :5432)
                                                                     |
                                                            volume: db-data
```

All three services share the network that Compose creates, and find each other by service name (`quotes-api`, `db`). Only `web` is published to the host.

## Endpoints

| Service | Endpoint | Description |
|---------|----------|-------------|
| quotes-api | `GET /quote` | Returns a random quote as JSON |
| quotes-api | `POST /quote` | Adds a quote (`{"text": "...", "author": "..."}`) |
| quotes-api | `GET /health` | Returns `{"status": "ok"}` |
| web | `GET /` | Page with a random quote and a form |
| web | `POST /add` | Sends the form to the API |

## Configuration

Copy the example environment file and set your own values:

```bash
cp .env.example .env
```

(On Windows PowerShell: `copy .env.example .env`)

Then edit `.env` and choose your own database password. The `.env` file is ignored by Git and must never be committed.

## Run

```bash
docker compose up --build
```

Open http://localhost:8000. Add a quote with the form, and refresh to see it appear at random.

## Useful commands

```bash
docker compose ps                  # status and health of each service
docker compose logs -f quotes-api  # follow the API logs
docker compose down                # stop and remove containers (data is kept)
docker compose down -v             # also deletes the database volume (data is lost)
```

## How it works

- **Startup order:** the database has a health check (`pg_isready`), and `quotes-api` uses `depends_on` with `condition: service_healthy`, so the API only starts once Postgres is ready.
- **Persistence:** the database files live in the named volume `db-data`, so quotes survive `docker compose down` and `up`.
- **Secrets:** passwords live in `.env`, which is ignored by Git. `.env.example` shows the variable names with placeholder values.
- **Failure handling:** if the API is down, the web page shows a friendly message instead of crashing.

## What I learned

- The difference between a container that has *started* and one that is *ready*.
- Why data needs a volume, and what `down` vs `down -v` does.
- How to keep configuration and secrets out of code and out of Git.