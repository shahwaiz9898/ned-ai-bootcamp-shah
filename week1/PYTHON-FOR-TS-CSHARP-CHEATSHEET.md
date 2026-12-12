# Python for TS & C# Engineers (Module 1 Instructor Cheat Sheet)

Read this 10 minutes before Saturday morning. You already know every software engineering concept in Module 1 (types, validation, persistence, REST APIs, SQL injection safety, unit testing, Git). The only new piece is Python syntax and standard library idioms.

---

## 1. Quick Syntax & Mental Model Map

| Concept | TypeScript / C# | Python Equivalent | Watch Out For |
|---|---|---|---|
| Block scope | `{ ... }` | 4-space indentation + `:` | Mixing tabs and spaces causes `IndentationError` |
| Null value | `null` / `undefined` | `None` | Always check `if x is None:` (not `== None`) |
| String interpolation | `` `Hi ${name}` `` / `$"Hi {name}"` | `f"Hi {name}"` | Cannot add `"Tickets: " + 5` (`TypeError`); use f-strings |
| Division (`/` vs `//`) | JS `/` (float), `Math.floor(a/b)` / C# `int / int` | `/` (always `float`), `//` (floor division) | `10 / 3 -> 3.333...`, `10 / 2 -> 5.0`, `10 // 3 -> 3` |
| Types & annotations | `const n: number = 5` | `n: int = 5` | Type hints are checked by tools/Pydantic, not enforced at runtime by default |
| Array / List | `Array<T>` / `List<T>` | `list[T]` (`[1, 2, 3]`) | Negative indexing works: `items[-1]` is the last item |
| Dictionary / Map | `Record<K, V>` / `Dictionary<K, V>` | `dict[K, V]` (`{"a": 1}`) | `d["missing"]` throws `KeyError`; use `d.get("missing", default)` |
| Immutable tuple | `readonly [A, B]` | `tuple[A, B]` (`(1, 2)`) | Single-item tuple needs trailing comma: `(1,)` |
| Unique set | `Set<T>` | `set[T]` (`{"a", "b"}`) | `{}` creates an empty `dict`, NOT a `set`; use `set()` |
| Filter + Map | `xs.filter(p).map(f)` | `[f(x) for x in xs if p(x)]` | Keep comprehensions to 1 line; use a `for` loop if nested |
| Function | `function add(a: number): number` | `def add(a: int) -> int:` | **Never** write `def f(xs=[]):`; use `xs: list | None = None` |
| Data model / DTO | `interface` / C# `record` | `@dataclass` or Pydantic `BaseModel` | `@dataclass` for internal models; `BaseModel` for API input validation |
| Resource cleanup | C# `using (var f = ...)` | `with path.open() as f:` | Auto-closes file or SQLite connection even on error |
| Cross-platform path | `path.join("a", "b")` / `Path.Combine` | `Path("a") / "b"` (`pathlib`) | Pass `encoding="utf-8"` and `newline=""` for CSV |
| Packages & env | `node_modules` + `package.json` | `.venv/` + `requirements.txt` (or `uv`) | Students forget `source .venv/bin/activate` before `pip`/`python` |
| Web API + Schema | Hono/Express + Zod / Minimal API | `FastAPI` + `Pydantic` | Auto-generates interactive Swagger UI at `/docs` |
| Parameterized SQL | Dapper `@id` / `$1` | `conn.execute("... WHERE id = ?", (id,))` | Single SQLite param still needs a tuple comma: `(ticket_id,)` |
| Unit tests + HTTP | Vitest / xUnit + `WebApplicationFactory` | `pytest` + `TestClient(app)` | Use pytest's built-in `tmp_path` fixture so tests never touch real DBs |
| Quick UI | React form calling API | `streamlit` (`ui.py`) | Streamlit re-runs the entire Python file top-to-bottom on every click |

---

## 2. f-String Format Specifiers Decoded (`{value:spec}`)

Everything **before** `:` is the Python expression; everything **after** `:` is how to format it (almost identical to C# `$"..."` format specifiers):

| Python f-string | Output (for `x = 10062.5`) | Meaning | C# / JS Equivalent |
|---|---|---|---|
| `f"{x}"` | `10062.5` | Plain value, no formatting | `` `${x}` `` / `$"{x}"` |
| `f"{3.56:.1f}"` | `3.6` | `f` = fixed-point decimal, `.1` = rounds to 1 decimal place | `$"{3.56:F1}"` / `(3.56).toFixed(1)` |
| `f"{x:.2f}"` | `10062.50` | Fixed decimal with 2 decimal places | `$"{x:F2}"` / `x.toFixed(2)` |
| `f"{x:,.0f}"` | `10,062` | `,` = thousand commas, `.0f` = 0 decimals | `$"{x:N0}"` |
| `f"{x:,.2f}"` | `10,062.50` | `,` = thousand commas, `.2f` = 2 decimals (currency) | `$"{x:N2}"` / `x.toLocaleString(...)` |

---

## 3. The 4 Python Quirks That Trip Up TS/C# Devs Most

1. **Mutable default arguments (Class 2):**
   - In TS/C#, `function add(items = [])` creates a fresh array per call.
   - In Python, `def add(items=[])` creates **one shared list** when the function is defined and reuses it across every call!
   - Always write: `def add(items: list | None = None): if items is None: items = []`.
2. **Truthiness of empty containers (Class 2):**
   - Empty `""`, `[]`, `{}`, `0`, and `None` are all falsy (`if not items:`).
   - If `0` is a valid number (for example `priority_count = 0`), check `if x is None:` rather than `if not x:`.
3. **Single-element tuple comma in SQLite (Class 4):**
   - `conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id))` raises `ProgrammingError` or `TypeError` because `(ticket_id)` is just parentheses around an `int`.
   - Always write the trailing comma: `(ticket_id,)`.
4. **Module imports & working directory (Class 3 & 4):**
   - Python resolves imports relative to the folder where you run `python` or `uvicorn`.
   - If students get `ModuleNotFoundError: No module named 'app'`, check `pwd` first: they are likely one folder above or below `08_class5_starter_repo/`.

---

## 4. Top 10 Student Questions & Plain Answers

1. **"`python` is not recognized" or runs Python 2/wrong version:**
   - Tell them to try `python3 --version` (macOS/Linux) or `py --version` (Windows), and confirm the VS Code bottom-right interpreter points to `.venv`.
2. **"Why do we use `dict.get('k')` instead of `dict['k']`?"**
   - Brackets crash with `KeyError` if the key is missing; `.get('k', fallback)` safely returns `None` or your fallback value.
3. **"When do I use `@dataclass` vs Pydantic `BaseModel`?"**
   - `@dataclass` is built into Python for clean internal data objects. Pydantic `BaseModel` validates untrusted JSON at API boundaries and auto-generates FastAPI `/docs`.
4. **"Why did `git status` show 2,000 files?"**
   - They forgot `.venv/` inside `.gitignore` before `git add .`. Show how to add `.venv/` to `.gitignore` and run `git rm -r --cached .venv`.
5. **"Why did `INSERT INTO tickets ...` disappear after I restarted?"**
   - Missing `conn.commit()` before closing the SQLite connection.
6. **"Why does Swagger `/docs` say `422 Unprocessable Entity`?"**
   - FastAPI + Pydantic rejected the request body before your route function even ran (missing field, blank string, or invalid `Literal` value). That is a feature, not a crash.
7. **"Why does Streamlit reset my screen on every click?"**
   - Streamlit re-executes the script top-to-bottom on every interaction; persistence in SQLite (via FastAPI) is what keeps state alive.
8. **"Why did my `pytest` test pass locally, then fail on the second run?"**
   - The test wrote to a real `tickets.db` instead of `tmp_path`, leaving old rows behind.
9. **"Can I use `uv` instead of `venv` + `pip`?"**
   - Yes: `uv` is faster (like `bun` for Python), while standard `venv` + `pip` is universal on every job/CI machine, so we show both.
10. **"How do I read a huge Python traceback?"**
    - Read the **bottom line first** (error type + message), then move up to the **last file you actually wrote** (ignore library internals above it).
