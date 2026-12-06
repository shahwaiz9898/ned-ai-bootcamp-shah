"""FastAPI 01: Minimal FastAPI WITHOUT Pydantic validation.

Use this live demo to show what goes wrong when an endpoint accepts a raw dict:
- Missing fields succeed silently
- Wrong types (e.g. title: 12345) get stored
- Invalid priorities ("banana") slip straight into your data

Run (from inside `week1/day2/03_fastapi/`):
    uvicorn 01_no_validation:app --reload

Or run (from inside `week1/day2/`):
    uvicorn 01_no_validation:app --app-dir 03_fastapi --reload

Note on uvicorn syntax:
    uvicorn <filename_without_py>:<FastAPI_variable> --reload
    - Do NOT include `.py` (uvicorn imports it as a Python module).
    - `:app` matches `app = FastAPI(...)` below.
    - Open http://127.0.0.1:8000/docs in your browser.

Try breaking it with curl:
    curl -X POST http://127.0.0.1:8000/todos \
      -H "Content-Type: application/json" \
      -d '{"title": 12345, "priority": "banana"}'
"""

from fastapi import FastAPI

# This app object is the main point of interaction of the application 
# with the client browser. The uvicorn server uses this object to listen 
# to clients request.
app = FastAPI(title="Todo API (No Validation Yet)")

todos: list[dict] = ['apple','nas']


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/todos")
def list_todos():
    return todos


@app.post("/todos")
def create_todo(payload: dict):
    # DANGER: No validation! Empty dict, numbers, or bogus priority all pass.
    todo = {
        "id": len(todos) + 1,
        "title": payload.get("title"),
        "priority": payload.get("priority"),
        "status": "open",
    }
    todos.append(todo)
    return todo

# PUT vs PATCH:
# - PUT   = FULL replacement: replaces the entire todo object with what you send.
#           Try sending ONLY {"status": "done"} to PUT: title & priority get wiped to null!
#           With PUT you must send the whole dict (title, priority, status).
# - PATCH = PARTIAL update: send ONLY the fields you want to change (e.g. {"status": "done"}),
#           and all other fields stay untouched.
# - DELETE = remove the resource with the given ID.


@app.put("/todos/{todo_id}")
def replace_todo(todo_id: int, payload: dict):
    # PUT replaces the entire todo dict (even if you only meant to change one field).
    for i, todo in enumerate(todos):
        if todo["id"] == todo_id:
            todos[i] = {
                "id": todo_id,
                "title": payload.get("title"),
                "priority": payload.get("priority"),
                "status": payload.get("status", "open"),
            }
            return todos[i]
    return {"error": "Todo not found"}


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    # DELETE removes the matching todo from the list.
    # `enumerate(todos)` gives BOTH the index `i` (0, 1, 2...) AND the item `todo` at once.
    # We need `i` here because `todos.pop(i)` removes by index and returns the deleted item.
    # (Alternative without enumerate: `for todo in todos: todos.remove(todo)`.)
    for i, todo in enumerate(todos):
        if todo["id"] == todo_id:
            deleted_todo = todos.pop(i)
            return deleted_todo
    return {"error": "Todo not found"}


@app.patch("/todos/{todo_id}")
def update_todo(todo_id: int, payload: dict):
    # PATCH updates ONLY the fields sent in `payload` (partial update).
    for todo in todos:
        if todo["id"] == todo_id:
            # DANGER: No validation! Any keys/values in payload will be added.
            todo.update(payload)
            return todo
    return {"error": "Todo not found"}