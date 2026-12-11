# Wiremit Transfer Service — Take-Home Practical

A small USD transfer API built for the Wiremit Graduate Trainee (Engineering) practical.

## Focus and design choices

My focus is **backend API correctness, data integrity and automated testing**. I used Python, FastAPI, SQLAlchemy and PostgreSQL because they make request validation, relational constraints and API tests straightforward to demonstrate. The fee is calculated with `Decimal`, not binary floating-point arithmetic, to avoid money-rounding errors.

## Business rules

- Transfer amount: USD 10.00 through USD 1,000.00 inclusive.
- Fee: 3% of the amount, with a USD 2.00 minimum.
- Total charged: amount + fee.
- New transfers start as `PENDING`.
- Only `PENDING` transfers can be cancelled.
- A recipient must belong to the customer creating the transfer.

## Run with Docker

1. Copy `.env.example` to `.env`.
2. Replace the local development password in `.env` with a strong local-only value. Do not commit `.env`.
3. Start the database and API:

   ```bash
   docker compose up --build
   ```

   PostgreSQL loads `schema.sql` and sample data on the first start of its data volume. The API is available at `http://localhost:8000`; interactive API docs are at `http://localhost:8000/docs`.

4. To stop:

   ```bash
   docker compose down
   ```

   To reset the database and reload sample data (this deletes the local volume):

   ```bash
   docker compose down -v
   docker compose up --build
   ```

## Run tests locally

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

API tests use an isolated in-memory SQLite database. The supplied Docker environment runs PostgreSQL.

## API endpoints

| Method | Path | Behaviour |
|---|---|---|
| GET | `/health` | Confirms API and database connectivity |
| POST | `/transfers` | Validates and creates a pending transfer |
| GET | `/transfers/{id}` | Retrieves one transfer |
| PATCH | `/transfers/{id}/cancel` | Cancels a pending transfer |
| GET | `/customers/{id}/transfers` | Lists transfers newest first; optional `?status=PENDING` filter |

Example request:

```json
{
  "customerId": 1,
  "recipientId": 1,
  "amount": "100.00"
}
```

Expected fee is `3.00`, total is `103.00`, and status is `PENDING`.

## SQL work

- `schema.sql`: PostgreSQL schema, constraints and sample data (3 customers, 4 recipients, 10 transfers).
- `queries.sql`: the three requested reporting queries.

## Assumptions and limitations

- The practical describes transfer creation and cancellation, not real payment processing. `PAID` and `FAILED` are included as statuses but no payment gateway is simulated.
- API request validation returns HTTP 422 for malformed or out-of-range payloads; business-rule failures such as an unknown customer or a recipient belonging to another customer return HTTP 400.
- The sample data is inserted by PostgreSQL's first-run initialization mechanism. If the database volume already exists, use `docker compose down -v` to recreate it.
- Authentication, idempotency keys, audit trails, currency conversion, rate limiting and production secrets management would be necessary before handling real money.

## Next improvements

1. Add authentication and authorization so customers can access only their own transfers.
2. Add idempotency keys to prevent duplicate submissions on retries.
3. Add integration tests against PostgreSQL in CI, in addition to the fast SQLite API tests.
4. Add structured audit events and observability.
5. Add a payment-provider integration behind a well-defined interface.

## Before presenting

Run the service from a clean Docker volume, create a valid transfer, try an invalid amount, cancel a pending transfer, and run all three queries from `queries.sql`. Be ready to explain the fee calculation, foreign keys, recipient ownership check and test database setup.
# wiremit-transfer-service
