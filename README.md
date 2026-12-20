# PSEB / NED University: AI Engineering Bootcamp

Standalone repository for weekly classroom demos, step-by-step student labs, TA starter repos, and instructor guides (aligned with the 13-module curriculum and Microsoft Azure AI-103 certification track).

- **Live Slides (GitHub Pages):** [zafarali110.github.io/ned-ai-bootcamp-slides](https://zafarali110.github.io/ned-ai-bootcamp-slides/) ([Slides Repo](https://github.com/ZafarAli110/ned-ai-bootcamp-slides))
- **[Portfolio guide for every module](./PORTFOLIO.md)** — Design mini projects and module projects that students can demonstrate, test and explain on GitHub and in interviews.
- **[Vector Playground](./playground/vectors/README.md)** — Explore vectors, cosine similarity and text features in 10 interactive lessons. Open [index.html](./playground/vectors/index.html) locally in a browser.
- **Week 1:** [week1/README.md](./week1/README.md)
  - **Day 1 (Saturday, Classes 1 to 3):** [week1/day1/](./week1/day1/) (`01_` through `13_` ordered Python scripts + Labs 1 to 3)
  - **Day 2 (Sunday, Classes 4 & 5):** [week1/day2/README.md](./week1/day2/README.md) (`01_pytest` -> `02_streamlit` -> `03_fastapi` -> `04_sqlite` -> `05_fullstack_inmemory` -> `06_fullstack_db` -> `07_ticket_tracker_reference` -> `08_class5_starter_repo`)
- **Week 2:** [week2/README.md](./week2/README.md)
  - **Day 1 (Saturday, Classes 1 to 3):** [week2/day1/](./week2/day1/) (`01_numpy` -> `02_pandas` -> `03_data_cleaning` -> `04_eda_and_visualization` + 3 Mini Applications + Labs 1 to 3)
  - **Day 2 (Sunday, Classes 4 & 5):** [week2/day2/](./week2/day2/) (`01_sql_joins` -> `02_etl_pipeline` -> `03_nextwatch_starter` + `CLASS-5-PROJECT-BRIEF.md`)

- **[Week 3 · Machine learning](./week3/README.md)** — [Interactive ML Playground](./playground/ml/index.html) · [Lesson map](./playground/ml/README.md)
  - **[Day 1 · Saturday](./week3/day1/README.md)** — Chapters 01–04 cover foundations, regression, classification, evaluation, trees and forests.
  - **[Day 2 · Sunday](./week3/day2/README.md)** — Chapters 05–08 cover feature preparation, pipelines, tuning, K-Means, inference and responsible ML.
  - **[Module 3 project · DeliveryIQ](./week3/day2/08_deliveryiq_starter/README.md)** — Build and audit a delivery warning app.

## Installing Python 3 (Windows & macOS)

Install Python 3.12+ from [python.org/downloads](https://www.python.org/downloads/).

### Windows
1. Download the Windows `.exe` installer from [python.org/downloads](https://www.python.org/downloads/) and run it.
2. **Important:** On the first screen, check **"Add python.exe to PATH"**, then click **Install Now**.
3. On the final screen, click **Disable path length limit** if offered.
4. Open a **fresh** Command Prompt or PowerShell window and verify:
   ```bash
   python --version
   ```

### macOS
- **Option A (Official Installer):** Download and run the macOS `.pkg` from [python.org/downloads](https://www.python.org/downloads/), then open Terminal and verify:
  ```bash
  python3 --version
  ```
- **Option B (Homebrew):**
  ```bash
  brew install python
  python3 --version
  ```

### Quick Classroom Setup Checklist
- **Command name:** Use `python` on Windows and `python3` (and `pip3`) on macOS/Linux.
- **Restart terminal & VS Code:** Any terminal opened *before* installing Python will not see the updated `PATH` until you open a new window.
- **VS Code interpreter:** Check the Python version in the bottom-right status bar of VS Code so your editor uses the same Python 3 installation.

## Packages & Installation (Staged by Day)
- **Day 1 (Classes 1 to 3):** **Zero extra packages required.** Every script in `week1/day1/` uses Python's built-in standard library only.
- **Day 2 (Classes 4 & 5):** Only install third-party packages when you reach testing, FastAPI, and Streamlit on Sunday:
  ```bash
  # Create & activate a virtual environment first
  python -m venv .venv
  source .venv/bin/activate        # Windows Git Bash: source .venv/Scripts/activate

  # Install as you introduce each topic in Class 4 (or all at once):
  pip install pytest               # Testing section
  pip install fastapi uvicorn pydantic httpx streamlit python-dotenv
  # Or install everything for Day 2 in one command:
  pip install -r week1/day2/requirements.txt
  ```

## Quick Start (Week 1)
```bash
# Day 1 scripts (no packages needed)
python week1/day1/01_variables_and_types.py
python week1/day1/09_ticket_tracker_combined.py --demo
python week1/day1/10_files_oop_persistence.py --demo

# Day 2 Class 5 starter repo (after activating .venv and installing requirements)
cd week1/day2/08_class5_starter_repo
pytest -v
```
