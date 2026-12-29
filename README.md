# ADN Logistics

A stores workflow: a unit asks for items, an officer approves, a depot reserves stock, and each step leaves a document and an audit entry.

**Stack:** FastAPI, SQLAlchemy, PostgreSQL (or SQLite), React, TypeScript.

All units, places and stock in this project are fictional.

## The workflow

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Submitted: Unit
    Submitted --> Approved: Control Officer
    Submitted --> Rejected: Control Officer, with a reason
    Approved --> Vouchered: Store Keeper, stock is reserved
    Vouchered --> Dispatched: Operations, after packing
    Dispatched --> Completed: received and inspected
```

Steps can't be skipped or repeated. If stock runs short, the voucher reserves what exists and issues a certificate for the rest.

## The interesting parts

- **Stock can't be promised twice.** Reserving is one `UPDATE` that rechecks the quantity in its `WHERE` clause, and a database constraint refuses negative stock. A test has 12 threads ask for 36 items when 20 exist.
- **Document numbers don't collide.** One upsert reads and increments the counter.
- **An audit entry is saved with its change, or neither is.**
- **Every route needs a login.** A test walks the whole API and fails if a new route is left open.
- **Two pairs of eyes.** Nobody can approve a demand they created.

## Run it

```bash
docker compose up -d                      # optional: PostgreSQL

cd backend
pip install -r requirements.txt
# for PostgreSQL: set DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5432/adn_db
python seed.py                            # prints the demo users and their password
uvicorn app.main:app --reload

cd ../frontend
npm install
npm run dev                               # http://localhost:5173
```

Without `DATABASE_URL`, it uses a local SQLite file.

| Setting | Default |
|---|---|
| `SECRET_KEY` | Random, so logins end when the server restarts |
| `CORS_ORIGINS` | `http://localhost:5173` |
| `VITE_API_URL` | `http://localhost:8000` |

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

They run on SQLite by default. Set `DATABASE_URL` to run them on PostgreSQL, as CI does. **They erase that database**, so never point them at real data.

## Known limits

- There are no migrations. Databases from earlier versions must be recreated.
- Users are added by the seed script. There is no user management screen.
- Ten wrong passwords block a user and address for five minutes. The count is kept in memory, per server process.
- The material, unit and depot lists are copied into the frontend instead of fetched.
- The frontend has a type-checked build but no tests of its own.
