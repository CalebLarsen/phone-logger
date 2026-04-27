# phone-logger

A tiny Flask service that accepts personal logging events from a phone (or
any HTTP client) and writes them to CSV / image files on disk.

## Endpoints

| Method | Path           | Body                                      | Writes                                  |
| ------ | -------------- | ----------------------------------------- | --------------------------------------- |
| POST   | `/log`         | `{"app": "...", "action": "..."}`         | `phone_usage.csv` (timestamp, app, action) |
| POST   | `/health`      | `{"metric": "...", "value": ..., "timestamp"?: "..."}` or a JSON array of those | `health_metrics.csv` (timestamp, metric, value) |
| POST   | `/upload-meal` | multipart `file=<image>`                  | `meals/meal_<YYYYMMDD_HHMMSS>.jpg`     |

All endpoints return JSON `{"status": "success", ...}` on 200 or
`{"error": "..."}` on failure.

## Configuration

| Env var               | Default     | Purpose                                    |
| --------------------- | ----------- | ------------------------------------------ |
| `PHONE_LOGGER_DATA_DIR` | `/app/data` | Where CSVs and `meals/` are written inside the container |
| `PHONE_LOGGER_DATA`   | `./data`    | Host path bind-mounted into the container at `/app/data` (see `docker-compose.yml`) |

## Security

**This service has no authentication.** It is meant to run on a private
network — a Tailnet, a home LAN behind a firewall, etc. — where only
trusted clients can reach the port. Do not expose port 5001 to the public
internet without putting an authenticating reverse proxy in front of it.

## Run

```sh
docker compose up -d --build
```

In production, set `PHONE_LOGGER_DATA` to an absolute path outside the
source checkout so writes never collide with the git tree:

```sh
PHONE_LOGGER_DATA=/var/lib/phone-logger docker compose up -d --build
```
