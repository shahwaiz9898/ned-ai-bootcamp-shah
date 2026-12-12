# Class 5 Project Brief: Mini Task/Ticket Tracker API

**Session:** Module 1, Class 5 (TA-Led Integration Sprint, Sunday 2:40 PM to 4:30 PM + Demos 4:30 PM to 5:00 PM)
**Starter Repo:** `week1/day2/08_class5_starter_repo/`

## Objective
Combine Python functions/classes, SQLite persistence, FastAPI, Pydantic validation, Streamlit, `pytest`, and Git into one working full-stack application.

---

## Setup Instructions
1. Copy or clone the `08_class5_starter_repo/` folder into your own working directory and initialize Git (`git init`, or push to your GitHub repo).
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows Git Bash: source .venv/Scripts/activate
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` (never commit `.env` or `*.db`).
4. Verify the baseline before making edits:
   ```bash
   pytest -v
   ```
   You should see **2 passed, 3 skipped**.

---

## Required Acceptance Criteria
Your submission must include all of the following:
1. **Create, List, and Update Tickets (FastAPI + SQLite):**
   - `GET /health` returns `{"status": "ok"}`.
   - `POST /tickets` creates a ticket in SQLite and returns HTTP `201`.
   - `GET /tickets` lists saved tickets from SQLite.
   - **TODO:** Implement `update_ticket()` in `app/db.py` and `PATCH /tickets/{ticket_id}` in `app/main.py` to update `status` and/or `priority`, returning HTTP `404` if the ticket ID does not exist.
2. **Input Validation (Pydantic):**
   - Reject empty `title` values and invalid `priority` or `status` values with HTTP `422`.
3. **Streamlit UI (`ui/streamlit_app.py`):**
   - Create new tickets and view existing tickets from the FastAPI backend.
   - **TODO:** Add UI controls so a user can update a ticket's status (e.g., `open` -> `in_progress` -> `done`) from Streamlit.
4. **Automated Tests (`>=3` passing `pytest` tests):**
   - **TODO:** Unskip and pass the 3 starter test stubs in `tests/test_tickets.py` (or write equivalent tests covering update, validation failure, and 404 handling) using `tmp_path` so tests do not touch your local `tickets.db`.
5. **Git & Documentation:**
   - Clean commit history (no `.venv/`, `.env`, or `*.db` files committed).
   - Updated `README.md` explaining how to install dependencies, run the API + UI, and run `pytest`.
6. **Live Demo (2 minutes):**
   - Show the running Streamlit UI + FastAPI `/docs` + passing `pytest -v` output and explain one design choice or bug you fixed.

## Stretch Goals (If You Finish Early)
- Filter tickets by `priority` or `status` in `GET /tickets` and add filter dropdowns in Streamlit.
- Display formatted `created_at` timestamps in the Streamlit table.
- Add `DELETE /tickets/{ticket_id}` with a corresponding `pytest` test.

---

## Grading Rubric (100 Points)
| Category | Weight | What "Full Credit" Looks Like |
|---|---|---|
| Functionality | 30% | Create, list, and update work end-to-end in FastAPI, SQLite, and Streamlit; data survives server restart |
| Code Structure & Readability | 20% | Clean separation between `schemas.py`, `db.py`, `main.py`, and `ui/`; clear function names, type hints, and docstrings |
| Tests & Validation | 20% | `>=3` meaningful passing `pytest` tests (including invalid input / 404 cases); Pydantic validates inputs; parameterized SQL queries |
| Git & README | 15% | Meaningful commits, working `.gitignore` (no secrets or `.db` committed), accurate setup/run steps in `README.md` |
| Explanation & Demo | 15% | Clear 2-minute walkthrough; student can explain their own `PATCH` route, SQL query, and test assertions |

---

## TA Facilitation Guide
- **Help students with:** virtual environment activation, reading tracebacks, understanding HTTP `404` vs `422`, and Git merge/ignore mistakes.
- **Do not:** write `update_ticket()`, the `PATCH` route, or the `pytest` assertions for the student. Ask them to read the `TestClient` error output and SQLite query parameters first.
- **Checkpoints:**
  - *30 min in:* Everyone has `pytest -v` passing the initial 2 tests and `uvicorn` running `/docs`.
  - *60 min in:* `update_ticket()` + `PATCH /tickets/{ticket_id}` working in Swagger `/docs`.
  - *90 min in:* Streamlit status update control + `>=3` tests passing + README updated.
