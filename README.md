# InfraGuard: Microservices behind an Nginx Gateway

A small microservices project: a **Quotes API** backed by PostgreSQL, a **web** service with a page and a form, and an **Nginx gateway** in front of both. Everything starts with one command, and the system keeps behaving sensibly when a service goes down.

## Architecture

```
Browser --> nginx (:8080) --+-- /     --> web (:8000) --+
                            |                           |  QUOTES_URL
                            +-- /api/ --> quotes-api (:5000) <--+
                                               |
                                          db (Postgres) -- volume: db-data
```

Only Nginx publishes a port to the host. `web`, `quotes-api` and `db` are reachable only inside the Compose network, and find each other by service name.

## Endpoints (through the gateway, http://localhost:8080)

| URL | Description |
|-----|-------------|
| `GET /` | Page with a random quote, an "Another quote" button and a form |
| `POST /add` | Form handler, forwards the quote to the API |
| `GET /health` | Web service health |
| `GET /api/quote` | Random quote as JSON |
| `POST /api/quote` | Adds a quote: `{"text": "...", "author": "..."}` |
| `GET /api/health` | API health |

Nginx strips the `/api` prefix, so `/api/quote` reaches the API as `/quote`.

## Configuration

Copy the example environment file and set your own values:

```bash
cp .env.example .env
```

(On Windows PowerShell: `copy .env.example .env`)

Then edit `.env` and choose your own database password. The `.env` file is ignored by Git and must never be committed.

## Run

```bash
docker compose up --build -d
```

Open http://localhost:8080. Ports 8000 and 5000 are intentionally **not** reachable from the host.

## How it handles failures

| Situation | Behaviour |
|-----------|-----------|
| API stopped | The page shows "Quotes are unavailable right now"; `/api/*` returns a JSON `503` from Nginx |
| API started again | Everything recovers by itself, with no restart of Nginx (it re-resolves service names every 5 seconds) |
| Database unreachable | The API returns a JSON `500` ("Database error"); the details go to the logs, not to the caller |
| Bad input (empty or non-string text, invalid JSON) | The API returns a JSON `400` with a message |
| A service crashes | `restart: unless-stopped` starts it again; a manual `docker compose stop` is respected |
| A slow service | Timeouts everywhere: 3 s from web to API, 3 s connect in Nginx, 5 s from API to database |
| Startup order | Health checks plus `depends_on: condition: service_healthy` |

### Try it yourself

```bash
docker compose stop quotes-api
curl -i http://localhost:8080/api/quote      # 503 with a JSON error
docker compose start quotes-api
docker compose ps                            # wait for (healthy)
curl -i http://localhost:8080/api/quote      # a quote again
```

(On Windows PowerShell, use `curl.exe` instead of `curl`.)

## Useful commands

```bash
docker compose ps                    # status and health of each service
docker compose logs -f nginx         # follow gateway logs (debug 502 errors here)
docker compose logs -f quotes-api    # follow API logs
docker compose down                  # stop and remove containers (data is kept)
docker compose down -v               # also deletes the database volume (data is lost)
```

## What I learned

- A reverse proxy gives users one entry point, and nothing can bypass it when the services publish no ports.
- Nginx looks up a hostname once at startup unless you use a resolver and a variable, which matters when containers are recreated.
- Restart policies react to crashes, health checks report whether a service works, and they do different jobs.
- Always set timeouts between services, so one slow service can't freeze another.
- A 400 means the caller sent bad input, a 500 means the server failed, and internal error details belong in the logs.

## Internship

This project was built during the remote [DevOps internship](https://www.skill-me-intern.in/internships/devops?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe DevOps internship](https://img.shields.io/static/v1?label=SkillMe&message=DevOps%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=1171)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=1171
