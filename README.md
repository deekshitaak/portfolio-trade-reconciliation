# Portfolio & Trade Reconciliation Platform

A prototype that compares synthetic broker and internal trade batches. Its Angular dashboard filters and pages through quantity, price, and settlement-date mismatches.

## Run locally

From the repository root, start the combined API with Python 3.12 or newer.

```sh
python -m pip install -r requirements.txt
python -m uvicorn api.main:app --reload
```

In another terminal, start the dashboard with Node.js 22 and open [the dashboard](http://localhost:4200).

```sh
cd dashboard
npm ci
npm start
```

| Endpoint | Purpose |
| --- | --- |
| `POST /api/trades/validate` | Validate a batch of trades and reject duplicate IDs. |
| `POST /api/reconcile` | Compare batches with matching trade IDs. |
| `GET /api/mismatches` | List seeded mismatches with `page`, `page_size`, and optional `field`. |
| `GET /api/session` | Inspect the demo principal with `Authorization: Bearer demo-analyst`. |

The API uses in-memory fixtures and the demo principal is hard-coded. For separate Docker service entry points, use `docker compose up --build`. Reconciliation, ingestion, and authentication use ports 8000, 8001, and 8002 respectively.

## SQL exercise

The PostgreSQL script creates a temporary table with one million synthetic trades and prints execution plans for the same query before and after creating a composite index.

```sh
docker compose --profile sql up -d postgres
docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U trade_demo -d trades < sql/query-demo.sql
```

## Checks and deployment

Run `python -m pip install -r requirements-dev.txt` and `python -m pytest` for API checks. GitHub Actions reports API coverage and builds the Angular application. The Kubernetes example in `deploy/reconciliation.yaml` targets the reconciliation service and requires an accessible image before applying it to an EKS cluster.
