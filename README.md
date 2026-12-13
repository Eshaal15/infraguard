# InfraGuard: Two Small Services in Containers

A tiny microservices project: a **Quotes API** that returns random quotes as JSON, and a **web** service that fetches a quote from the API and displays it on a page. Both run in Docker containers on a shared network.

## Architecture

```
 Browser  --->  web (Flask, :8000)  --->  quotes-api (Flask, :5000)
                      |                          |
                      +------ Docker network: infraguard ------+
```

The web service reads the API address from the `QUOTES_URL` environment variable, so nothing is hardcoded.

## Endpoints

| Service | Endpoint | Description |
|---------|----------|-------------|
| quotes-api | `GET /quote` | Returns a random quote as JSON |
| quotes-api | `GET /health` | Returns `{"status": "ok"}` |
| web | `GET /` | Page showing a quote from the API |

## Configuration

Copy the example environment file and set your own values:

```bash
cp .env.example .env
```

(On Windows PowerShell: `copy .env.example .env`)

Then edit `.env` and choose your own database password. The `.env` file is ignored by Git and must never be committed.

## Run with Docker

```bash
# Build the images
docker build -t quotes-api ./quotes-api
docker build -t web ./web

# Create the network
docker network create infraguard

# Start the API (reachable by name on the network)
docker run -d --rm --name quotes-api --network infraguard quotes-api

# Start the web service
# Start the web service
docker run -d --rm --name web --network infraguard -e QUOTES_URL=http://quotes-api:5000/quote -p 8000:8000 web
```

Open http://localhost:8000 to see a quote.

## Stop everything

```bash
docker stop web quotes-api
docker network rm infraguard
```

## What I learned

- Containers on a user-defined network find each other by name.
- Configuration (the API URL) belongs in environment variables, not in code.
- The web service handles API failures gracefully instead of crashing.