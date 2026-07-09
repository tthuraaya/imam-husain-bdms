# Al Husain Blood Donation Management System

A complete, working implementation of the system described in `Proposal_ihbdc.pdf`:
real authentication (JWT + role-based access control), a live donor queue,
and an AI module that predicts waiting times from real historical event data.

## What's included

- **Real authentication** — donors self-register (email + password, hashed with
  bcrypt); doctors, volunteers, and admins log in with seeded staff accounts.
  Every protected endpoint checks a JWT and the caller's role.
- **A working AI wait-time engine** (`ai_estimator.py`) — trains a small
  regression model per checkpoint (Registration, Medical Screening, Blood
  Donation, Recovery Zone) on real `Attendance` records (how long donors
  actually spent at each stage), factoring in current congestion and time of
  day. It starts with sensible defaults on a brand-new campaign (cold start)
  and gets smarter as real donations happen. Every queue advance/defer
  recomputes estimates for everyone still waiting, and logs predicted vs.
  actual time to `PredictionHistory` so accuracy can be charted.
- **Three live charts** wired to real data on the doctor and volunteer
  dashboards: donation intake trend, eligibility breakdown, and AI prediction
  accuracy over time.
- **Donor dashboard** — logged-in donors are auto-tracked (no need to type
  their ticket number), see their AI-estimated wait with a confidence badge,
  and see their real donation history.
- **Public queue board** (`queue_board.html`) — unauthenticated waiting-room
  display, unaffected by the new login requirements.
- Same visual theme throughout — only functionality was added.

## 1. Install PostgreSQL & Python dependencies

```bash
# Postgres (skip if you already have it)
sudo apt-get install postgresql postgresql-contrib

# Python packages
pip install -r requirements.txt
```

## 2. Create the database

```bash
sudo -u postgres createdb al_husain_bdms
sudo -u postgres psql -d al_husain_bdms -f database.sql
```

(The API also auto-creates the schema on first startup if the database is
empty, so this step is optional — but running it yourself lets you inspect
the schema first.)

## 3. Configure environment variables (optional)

The backend works out of the box against a local Postgres with user
`postgres` and no password. To point it elsewhere, set:

```bash
export BDMS_DB_HOST=localhost
export BDMS_DB_NAME=al_husain_bdms
export BDMS_DB_USER=postgres
export BDMS_DB_PASSWORD=yourpassword
export BDMS_DB_PORT=5432
export BDMS_JWT_SECRET=some-long-random-string   # change this in production!
```

## 4. Run the API

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

On first run it will print seeded staff credentials, e.g.:

```
Seeded doctor account -> doctor@alhusain.org / ChangeMe123!
Seeded volunteer account -> volunteer@alhusain.org / ChangeMe123!
Seeded admin account -> admin@alhusain.org / ChangeMe123!
```

**Change these passwords (or delete/recreate the accounts) before any real
use.**

## 5. Run the frontend

Any static file server works, e.g.:

```bash
python3 -m http.server 5500
```

Then open `http://localhost:5500/index.html`.

The frontend automatically talks to the API at
`http://<same-hostname>:8000` (see `API_BASE` in `auth.js`) — if you deploy
the API somewhere else, edit that one line.

## Roles & pages

| Role       | Dashboard         | How to get an account                       |
|------------|--------------------|----------------------------------------------|
| donor      | `donor.html`       | Self-register at `register.html`             |
| doctor     | `doctor.html`      | Seeded account (see above)                    |
| volunteer  | `volunteer.html`   | Seeded account (see above)                    |
| admin      | `volunteer.html`   | Seeded account — has volunteer + doctor access|

`queue_board.html` needs no login (public waiting-room display).

## How the AI estimate actually works

Each time a donor moves to a new checkpoint, the backend:

1. Retrains a tiny linear regression per checkpoint on real
   `Attendance` durations (falls back to fixed defaults until ~6+ real
   samples exist per checkpoint).
2. Counts how many donors are genuinely ahead of this one at that
   checkpoint right now.
3. Predicts that checkpoint's duration plus the average duration of every
   remaining checkpoint, and stores the total as `EstimatedWaitTime`.
4. Recomputes the same thing for everyone else still waiting at the
   checkpoint the donor just left (since the queue just got shorter).
5. Logs the predicted vs. actual time once the donor leaves that
   checkpoint, so `PredictionHistory` — and the AI accuracy chart — reflect
   real performance.

You can inspect a live estimate breakdown any time via
`GET /api/ai/estimate/{queue_number}` (no auth required, same as ticket
tracking).
