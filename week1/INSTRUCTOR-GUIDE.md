# Module 1 Instructor Playbook: Python & Software Engineering Foundations

**Format:** Weekend Bootcamp (Saturday & Sunday, 9:00 AM to 5:00 PM)
**Domain Thread:** Mini Task/Ticket Tracker (evolves from a 15-line script on Sat AM to a tested FastAPI + SQLite + Streamlit app on Sun PM)

---

## How to Run This Weekend (Zero-Guesswork Flow)

1. **Friday night (10 minutes):** Read [PYTHON-FOR-TS-CSHARP-CHEATSHEET.md](./PYTHON-FOR-TS-CSHARP-CHEATSHEET.md). You already know the engineering concepts; that sheet maps Python syntax directly from TypeScript and C#.
2. **In class, open the slides and press `N`:** Every slide in Day 1 and Day 2 has **Speaker Notes** (`Say:`, `TS/C# mental model:`, and `Demo/Lab:` pointers). Students see only the projector slide; you see your cue cards.
3. **Follow the 5 teaching blocks below in order:** Each block gives you the exact flow: **Slides -> Live Demo Command -> What to Point Out -> Student Lab & Time Box**.
4. **Keep the ~40/60 rhythm:** Teach and live-code for ~20 to 30 minutes, then immediately switch to the hands-on lab while you and the TA walk the room.

---

## Weekend Timetable

### Saturday (Day 1 Slides: `module-01-day-1`, Classes 1 to 3)
| Time | Block | Mode | Artifact |
|---|---|---|---|
| 09:00 - 09:30 | Kickoff & Setup Check | Trainer + TA | Day 1 Kickoff slides; TA fixes installs |
| 09:30 - 11:15 | **Class 1:** Python Basics (`01` to `04`) & Lab 1 | Teach + Lab | `day1/01_variables_and_types.py` -> `04_cli_input_basics.py` + `day1/lab1_estimator.md` |
| 11:15 - 11:30 | Break | | |
| 11:30 - 13:00 | **Class 2 (Part A):** Booleans, Loops, Collections, Functions (`05` to `08`) | Teach + Demo | `day1/05_booleans_and_conditionals.py` -> `08_functions_and_methods.py` |
| 13:00 - 14:00 | Lunch & Prayer Break | | |
| 14:00 - 15:00 | **Class 2 (Part B):** Combined Tracker & Lab 2 | Demo + Lab | `day1/09_ticket_tracker_combined.py` + `day1/lab2_cli_tracker.md` |
| 15:00 - 15:15 | Break | | |
| 15:15 - 17:00 | **Class 3:** File I/O, OOP, Dataclasses & Lab 3 (`10` to `12`) | Teach + Lab | `day1/10_file_io_basics.py` -> `12_oop_and_persistence.py` + `day1/lab3_persistent_store.md` |

### Sunday (Day 2 Slides: `module-01-day-2`, Classes 4 & 5)
| Time | Block | Mode | Artifact |
|---|---|---|---|
| 09:00 - 09:40 | **Git & GitHub Basics** | Teach + Micro-Lab | `status/diff/add/commit/log`, `.gitignore`, `README`, branch/PR, 1-slide merge conflict overview |
| 09:40 - 10:15 | **`pytest` & Debugging Basics** | Demo + Micro-Lab | `day2/test/pytest_basics_01.py`, `day2/test/test_01_pytest_basics.py`, `day2/test/test_01b_day1_math_helper.py` |
| 10:15 - 11:15 | **Streamlit Basics -> Incremental Todo UI** | Demo + Lab | `day2/streamlit/01_hello_text.py` -> `07_todo_step2_filter_done.py`, `day2/lab_streamlit_todo.md` |
| 11:15 - 11:30 | Break | | |
| 11:30 - 12:25 | **HTTP/REST + FastAPI + Pydantic + Tests** | Demo + Lab | `day2/04_fastapi_no_validation.py`, `day2/test/fastapi_todo_memory_05.py`, `day2/test/test_05_fastapi_todo_memory.py` |
| 12:25 - 13:00 | **Bind Streamlit -> FastAPI** | Demo + Check | `day2/streamlit/08_todo_step3_fastapi.py` calling `test/fastapi_todo_memory_05.py` |
| 13:00 - 14:00 | Lunch & Prayer Break | | |
| 14:00 - 14:40 | **SQLite Persistence & `.env`** | Demo | `day2/07_sqlite_basics.py` -> `day2/class4_ticket_api/` (same tests + UI, now persisted!) |
| 14:40 - 16:30 | **Class 5:** TA-Led Integration Sprint | Sprint | `day2/CLASS-5-PROJECT-BRIEF.md` + `day2/08_class5_starter_repo/` |
| 16:30 - 17:00 | Live Student Demos & Wrap-up | Demos | 4 to 5 quick 2-min demos + 100-pt rubric |

---

## Step-by-Step Block Playbooks

### Block 1: Kickoff & Class 1 (Saturday 09:00 - 13:00)
1. **Slides:** Present the **Kickoff** and **Class 1** sections of `module-01-day-1` (press `N` for your talking cues). Day 1 stays **100% plain Python** (no `: int` / `: float` annotations yet): start with the 6 building blocks, variables, data types, string formatting & methods, basic functions, functions vs methods, and a high-level classes overview before tracebacks.
2. **Setup Check (09:00 - 09:30):** Have everyone run `python --version`, `git --version`, and `pwd`. Let the TA fix broken PATH or VS Code issues while you keep moving.
3. **Live Demos (`day1/01_` through `day1/04_` in order):**
   - Run `python week1/day1/01_variables_and_types.py` (variables, `type()`, `int()`/`float()` conversions).
   - Run `python week1/day1/02_strings_and_methods.py` (string methods, f-strings, rounding `{3.56:.1f}` -> `3.6`).
   - Run `python week1/day1/03_operators_and_tracebacks.py` (math, `/` vs `//`, `=` vs `==`, live `TypeError` + `ValueError` tracebacks).
   - Run `python week1/day1/04_cli_input_basics.py` (beginner CLI `input()`, `.strip()`, calculator & unit converter).
4. **Assign Lab 1 (`day1/lab1_estimator.md`, 25 min):**
   - Students create `my_labs/lab1_estimator.py`, convert inputs safely with `try/except ValueError`, compute the 15% buffer, and drill the `TypeError` fix.
   - Reference solution is inside the collapsible `<details>` block at the bottom of `lab1_estimator.md`.

---

### Block 2: Class 2 (Saturday 14:00 - 17:00)
1. **Slides:** Present the **Class 2** section of `module-01-day-1` (`if/elif/else`, `for/while/range()`, `list`/`tuple`/`dict`/`set`, slicing, comprehensions, functions, mutable default trap).
2. **Live Demos (`day1/05_` through `day1/09_` in order):**
   - Run `python week1/day1/05_booleans_and_conditionals.py` (boolean expressions, truthy/falsy values, `if/elif/else`, `is None`).
   - Run `python week1/day1/06_loops.py` (`for`, `range()`, `while`, avoiding infinite loops, `break`, `continue`).
   - Run `python week1/day1/07_collections_and_comprehensions.py` (`list`, `tuple`, `dict.get()`, `set`, slicing, list/dict comprehensions).
   - Run `python week1/day1/08_functions_and_methods.py` (`def`, local scope, `len(x)` vs `x.append()`, safe `None` default).
   - Run `python week1/day1/09_ticket_tracker_combined.py --demo` (then run interactively without `--demo`) to show everything combined in one menu-driven CLI tracker.
3. **Assign Lab 2 (`day1/lab2_cli_tracker.md`, 35 min):**
   - Students copy `day1/09_ticket_tracker_combined.py` to `my_labs/lab2_cli_tracker.py` and implement `filter_by_priority()` (comprehension) and `mark_done()` (error-safe ID lookup).

---

### Block 3: Class 3 (Saturday 15:15 - 17:00)
1. **Slides:** Present the **Class 3** section of `module-01-day-1` (`pathlib`, JSON/CSV, `try/except/else/finally`, modules, **where `: int` / `: float` optional type hints come from**, `@dataclass`, composition vs inheritance, docstrings, `venv`, `.env` secrets).
2. **Live Demos (`day1/10_` through `day1/12_`):**
   - Run `python week1/day1/10_file_io_basics.py` (beginner File I/O: `Path("sample_data")`, write/append/read `.txt`, `.json`, `.csv`, `FileNotFoundError`).
   - Run `python week1/day1/11_oop_basics.py` (classes, objects, `__init__`, `self`, methods, composition `TicketBoard` vs inheritance `BugTicket`).
   - Run `python week1/day1/12_oop_and_persistence.py --demo` and explain why data survived across two separate `TicketStore` instances.
   - Run `python week1/day1/math_helper.py` vs `python week1/day1/13_modules_and_imports.py` to show `import`, `from ... import ...`, and `if __name__ == "__main__":`.
   - Open `12_oop_and_persistence.py` and point to:
     - Classic `class Ticket:` comment vs `@dataclass class Ticket` (like a C# `record`).
     - `-> list[Ticket]` return-type hint on `TicketStore.load()`.
     - `TicketStore.load()`: `try / except FileNotFoundError / except json.JSONDecodeError / else / finally`.
     - `TicketStore.export_csv()`: `with csv_path.open("w", newline="", encoding="utf-8")`.
     - `os.getenv("BOOTCAMP_ENV", "local-dev")`: why API/Azure keys go in `.env`, never in Python code or Git.
3. **Assign Lab 3 (`day1/lab3_persistent_store.md`, 30 min):**
   - Students create `.venv`, copy `day1/12_oop_and_persistence.py` to `my_labs/lab3_persistent_store.py`, add `TicketStore.update_status()`, verify persistence across restarts, and run the corrupt-JSON recovery drill.

---

### Block 4: Class 4 (Sunday 09:00 - 14:40, with Break & Lunch)
1. **Git & GitHub (09:00 - 09:40):** Walk through `status`, `diff`, `add`, `commit`, `log`, `.gitignore` (blocking `.venv/`, `.env`, `*.db`), `README.md`, feature branch + PR, and a 1-slide overview of merge conflicts (no deep conflict drill).
2. **`pytest` & Debugging Basics (09:40 - 10:15):**
   - Run `pytest -v week1/day2/test/test_01_pytest_basics.py week1/day2/test/test_01b_day1_math_helper.py` to teach Arrange-Act-Assert (normal, edge, `with pytest.raises`, `@pytest.mark.parametrize`) on plain functions and Day 1's `math_helper.py`, plus reading a traceback and setting 1 breakpoint.
3. **Streamlit Basics -> Incremental Todo UI (10:15 - 11:15):**
   - Walk `day2/streamlit/` in order: `01_hello_text.py` -> `02_inputs_and_buttons.py` -> `03_layout_and_table.py` (Student Dashboard, no `pandas`) -> `04_session_state_counter.py` (`st.session_state` in server RAM vs DevTools `sessionStorage`/`localStorage`/cookies) -> `05_basic_form.py` (`st.form`).
   - Assign `day2/lab_streamlit_todo.md` (25 min): students build the Todo UI incrementally (`06_todo_step1_add_list.py` -> `07_todo_step2_filter_done.py`) and observe data disappearing on browser refresh. Mention the Register/Login UI as a take-home exercise.
4. **HTTP/REST + FastAPI + Pydantic + Endpoint Tests (11:30 - 12:25):**
   - Start `uvicorn 04_fastapi_no_validation:app --app-dir week1/day2 --reload`, hit it with `curl` and `/docs`, and **intentionally break it** with bad JSON (`{"title": 12345, "priority": "banana"}`).
   - Switch to `uvicorn fastapi_todo_memory_05:app --app-dir week1/day2/test --reload` to show Pydantic fixing validation (`422`), proper REST status codes (`201`, `404`), and Swagger `/docs`.
   - Exercise (15 min): students write `TestClient` tests like `pytest -v week1/day2/test/test_05_fastapi_todo_memory.py`.
5. **Bind Streamlit -> FastAPI (12:25 - 13:00):**
   - Keep `fastapi_todo_memory_05` running and start `streamlit run week1/day2/streamlit/08_todo_step3_fastapi.py` to show `st.session_state` replaced by `httpx` calls.
6. **SQLite Persistence & `.env` (14:00 - 14:40, right after lunch):**
   - Run `python week1/day2/07_sqlite_basics.py` to teach `CREATE TABLE`, `INSERT`, `SELECT`, `UPDATE`, `DELETE`, `WHERE`, `?` placeholders vs SQL injection, and `os.getenv()`.
   - Snap the full stack together with `day2/class4_ticket_api/`:
     ```bash
     uvicorn class4_ticket_api.main:app --app-dir week1/day2 --reload
     pytest -v week1/day2/class4_ticket_api/test_api.py
     streamlit run week1/day2/class4_ticket_api/ui.py
     ```
   - Point out the architecture payoff: swapping in-memory storage for SQLite leaves the API contract, `pytest` tests (`tmp_path`), and Streamlit UI intact.

---

### Block 5: Class 5 Integration Sprint & Demos (Sunday 14:40 - 17:00)
1. **Slides:** Show the last 2 slides of `module-01-day-2` (Starter Repo Baseline + 100-Point Rubric).
2. **Hand off `day2/08_class5_starter_repo/` + `day2/CLASS-5-PROJECT-BRIEF.md`:**
   - Have students verify `pytest -v` shows **2 passed, 3 skipped** before editing anything.
   - TA leads troubleshooting (`venv`, tracebacks, `404` vs `422`, Git `.gitignore`), while students implement `update_ticket()` in `app/db.py`, `PATCH /tickets/{ticket_id}` in `app/main.py`, Streamlit status controls in `ui/streamlit_app.py`, and unskip/pass the 3 tests in `tests/test_tickets.py`.
3. **Wrap-up Demos (16:30 - 17:00):** Pick 4 to 5 students/pairs for 2-minute live demos and score against the 100-point rubric (`Functionality 30%`, `Code Structure 20%`, `Tests & Validation 20%`, `Git & README 15%`, `Demo 15%`).
