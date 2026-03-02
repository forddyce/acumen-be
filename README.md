# Acumen — Customer Data Pipeline Demo

A two-service demo that shows a Flask mock API being ingested into PostgreSQL via a FastAPI + [dlt](https://dlthub.com/) pipeline, all wired together with Docker Compose.

## Services

| Service | Tech | Port |
|---------|------|------|
| `mock-server` | Flask 3 | 5000 |
| `pipeline-service` | FastAPI 0.135.1 + dlt 1.22.22 | 8000 |
| `postgres` | PostgreSQL 15 | 5432 |

## Quick Start

```bash
# Docker Compose V2 (recommended — bundled with Docker Engine)
docker compose up -d --build

# Docker Compose V1 (legacy standalone binary)
docker-compose up -d --build
```

Wait ~10 seconds for all services to become healthy, then:

```bash
# Health checks
curl http://localhost:5000/api/health
curl http://localhost:8000/api/health

# Browse mock data (Flask)
curl http://localhost:5000/api/customers?page=1&limit=5
curl http://localhost:5000/api/customers/1

# Trigger ingestion (Flask → PostgreSQL via dlt)
curl -X POST http://localhost:8000/api/ingest

# Query ingested data from the database
curl http://localhost:8000/api/customers?page=1&limit=5
curl http://localhost:8000/api/customers/1
```

## API Reference

### Mock Server (Flask — port 5000)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/customers?page=1&limit=10` | Paginated customer list |
| GET | `/api/customers/{id}` | Single customer (404 if missing) |

### Pipeline Service (FastAPI — port 8000)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/ingest` | Fetch from Flask, upsert into PostgreSQL |
| GET | `/api/customers?page=1&limit=10` | Paginated results from DB |
| GET | `/api/customers/{id}` | Single customer from DB (404 if missing) |

Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Project Structure

```
acumen/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py                  # Flask application
│   ├── data/customers.json     # 25 seed customers
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py                 # FastAPI application
    ├── database.py             # SQLAlchemy engine & session
    ├── models/
    │   └── customer.py         # ORM model
    ├── services/
    │   └── ingestion.py        # dlt pipeline definition
    ├── Dockerfile
    └── requirements.txt
```

## Tear Down

```bash
# V2
docker compose down -v

# V1
docker-compose down -v
```
