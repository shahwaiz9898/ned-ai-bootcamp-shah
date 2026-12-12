# Week 1: Python & Software Engineering Foundations

Weekend 1 teaching package for the PSEB / NED University AI Engineering Bootcamp (Saturday & Sunday, 9:00 AM to 5:00 PM).

## Learning Objectives
By the end of Week 1, you will be able to:
- Write clean, readable Python using types, collections, functions, modules, file I/O, and classes (`@dataclass`).
- Version your work with Git/GitHub and verify behavior with automated `pytest` tests.
- Build and test a real REST API with FastAPI + Pydantic, persist records safely in SQLite with parameterized queries, and wire a working Streamlit UI on top.

## Where This Learning Applies & What You Can Build
Every production AI system is still a software application under the hood. With Week 1 alone, you can build:
- **Internal tools & CLI utilities:** Log analyzers, effort estimators, file/JSON automation scripts.
- **Backend APIs:** FastAPI microservices with Pydantic schema validation and SQLite persistence.
- **Interactive web apps:** Rapid Streamlit frontends connected to your own backend APIs (ticket trackers, expense trackers, inventory apps).

## Bigger Picture: AI Engineering & Azure AI-103
- **Why this comes before AI models:** An LLM or ML model sitting in a notebook is not a product. FastAPI is how you expose AI endpoints, Pydantic is how you enforce structured LLM outputs (Module 5), SQLite/SQL is how you store chat history and telemetry, `pytest` is how you run automated AI evaluations, and Streamlit is how you demo your AI apps.
- **Azure AI-103 alignment:** The *Microsoft Certified: Azure AI Apps and Agents Developer Associate (AI-103)* exam tests building, validating, securing, and deploying Python-based AI services and agent backends. Week 1 establishes the exact Python, REST/JSON, validation, testing, and environment-config (`.env`) habits you will use in Modules 5, 6, 7, 8, and 10.

## Start Here: How Everything Connects

1. **[SYLLABUS.md](./SYLLABUS.md):** Official Week 1 syllabus checklist (Day 1 = Classes 1 to 3; Day 2 = Classes 4 & 5).
2. **[PYTHON-FOR-TS-CSHARP-CHEATSHEET.md](./PYTHON-FOR-TS-CSHARP-CHEATSHEET.md)** (10-min instructor prep): Maps every Week 1 Python concept directly from TypeScript & C#/.NET, plus f-string formatting and top 10 student Q&As.
3. **[INSTRUCTOR-GUIDE.md](./INSTRUCTOR-GUIDE.md)** (classroom playbook): Step-by-step Sat & Sun schedule linking exact slides -> exact numbered files -> exact student labs.
4. **[day1/](./day1/)** (**Saturday: Classes 1, 2, and 3**): Walk straight down `01_` to `12_` in VS Code (Class 1 = `01`–`04`, Class 2 = `05`–`09`, Class 3 = `10`–`12`), plus Labs 1 to 3.
5. **[day2/](./day2/)** (**Sunday: Classes 4 and 5**): `class4_ticket_api/` (FastAPI + Pydantic + SQLite + `pytest` + Streamlit), `lab4_fastapi_sqlite_pytest.md`, `CLASS-5-PROJECT-BRIEF.md`, and `08_class5_starter_repo/`.

## Directory Map
```text
week1/
├── README.md
├── SYLLABUS.md                          # Official Week 1 outline (Classes 1 to 5)
├── PYTHON-FOR-TS-CSHARP-CHEATSHEET.md
├── INSTRUCTOR-GUIDE.md
├── day1/                                # Saturday: Classes 1, 2 & 3 (zero extra packages)
│   ├── 01_variables_and_types.py        # Class 1: variables, types, conversions
│   ├── 02_strings_and_methods.py        # Class 1: string methods, f-strings, rounding
│   ├── 03_operators_and_tracebacks.py   # Class 1: math, / vs //, = vs ==, tracebacks
│   ├── 04_cli_input_basics.py           # Class 1: beginner CLI input(), calculator, converter
│   ├── 05_booleans_and_conditionals.py  # Class 2: booleans, truthy/falsy, if/elif/else
│   ├── 06_loops.py                      # Class 2: for, range, while, break, continue
│   ├── 07_collections_and_comprehensions.py # Class 2: list, tuple, dict, set, slicing, comprehensions
│   ├── 08_functions_and_methods.py      # Class 2: def, scope, functions vs methods
│   ├── math_helper.py                   # Class 2: reusable helper module (runnable + importable)
│   ├── 09_modules_and_imports.py        # Class 2: import math_helper & __name__ == "__main__"
│   ├── 10_ticket_tracker_combined.py    # Class 2: combined menu-driven CLI Ticket Tracker
│   ├── 11_file_io_basics.py             # Class 3: beginner File I/O (Path, txt, json, csv)
│   ├── 12_oop_basics.py                 # Class 3: classes, inheritance, composition, encapsulation, polymorphism
│   ├── 13_oop_and_persistence.py        # Class 3: @dataclass, type hints, TicketStore persistence
│   ├── lab1_estimator.md
│   ├── lab2_cli_tracker.md
│   └── lab3_persistent_store.md
└── day2/                                # Sunday: Classes 4 & 5
    ├── requirements.txt
    ├── class4_ticket_api/
    ├── lab4_fastapi_sqlite_pytest.md
    ├── CLASS-5-PROJECT-BRIEF.md
    └── 08_class5_starter_repo/
```

## Packages & Installation (Only When Needed)
- **Day 1 (`day1/`, Classes 1 to 3):** **No packages to install.** Uses Python's standard library only.
- **Day 2 (`day2/`, Classes 4 & 5):** Create a virtual environment and install packages only when you reach testing and APIs:
  ```bash
  python -m venv .venv
  source .venv/bin/activate        # Windows Git Bash: source .venv/Scripts/activate

  # Option 1: Install stage-by-stage during Class 4
  pip install pytest                                      # Testing section
  pip install fastapi uvicorn pydantic httpx              # FastAPI + API tests
  pip install streamlit python-dotenv                     # Streamlit UI + .env

  # Option 2: Install all Day 2 packages at once
  pip install -r day2/requirements.txt
  ```

## Quick Run Commands

### Run Day 1 Scripts (`01` -> `13`, Zero Extra Packages)
```bash
python week1/day1/01_variables_and_types.py
python week1/day1/02_strings_and_methods.py
python week1/day1/03_operators_and_tracebacks.py
python week1/day1/04_cli_input_basics.py
python week1/day1/05_booleans_and_conditionals.py
python week1/day1/06_loops.py
python week1/day1/07_collections_and_comprehensions.py
python week1/day1/08_functions_and_methods.py
python week1/day1/math_helper.py
python week1/day1/09_modules_and_imports.py
python week1/day1/10_ticket_tracker_combined.py --demo
python week1/day1/11_file_io_basics.py
python week1/day1/12_oop_basics.py
python week1/day1/13_oop_and_persistence.py --demo
```

### Run Day 2 Class 4 API Tests & Class 5 Starter Repo (Inside Activated `.venv`)
```bash
pytest -v week1/day2/class4_ticket_api/test_api.py
pytest -v week1/day2/08_class5_starter_repo/tests/test_tickets.py
```
