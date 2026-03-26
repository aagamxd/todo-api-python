"""
To-Do REST API — Python / Flask
Full CRUD API with proper HTTP status codes and JSON responses.

Endpoints:
  GET    /todos          → list all todos
  GET    /todos/<id>     → get one todo
  POST   /todos          → create a todo
  PUT    /todos/<id>     → update a todo
  DELETE /todos/<id>     → delete a todo

Setup:
  pip install flask
  python app.py

Test with curl:
  curl http://localhost:5000/todos
  curl -X POST http://localhost:5000/todos -H "Content-Type: application/json" \
       -d '{"title": "Build a great portfolio"}'
"""

from flask import Flask, jsonify, request, abort
from datetime import datetime, timezone
import uuid

app = Flask(__name__)

# ── In-memory store ──────────────────────────────────────────────
# In production, replace this with a real database (SQLite / PostgreSQL)
todos: dict[str, dict] = {}

# Seed some data
def _seed():
    for title in ["Learn Flask", "Build a REST API", "Push to GitHub"]:
        _create_todo(title)

def _create_todo(title: str, description: str = "") -> dict:
    todo_id = str(uuid.uuid4())
    todo = {
        "id":          todo_id,
        "title":       title,
        "description": description,
        "completed":   False,
        "created_at":  datetime.now(timezone.utc).isoformat(),
        "updated_at":  datetime.now(timezone.utc).isoformat(),
    }
    todos[todo_id] = todo
    return todo

_seed()

# ── Helpers ──────────────────────────────────────────────────────
def get_todo_or_404(todo_id: str) -> dict:
    if todo_id not in todos:
        abort(404, description=f"Todo '{todo_id}' not found.")
    return todos[todo_id]

def validate_json_body(*required_fields: str):
    body = request.get_json(silent=True)
    if body is None:
        abort(400, description="Request body must be valid JSON.")
    for field in required_fields:
        if field not in body or not str(body[field]).strip():
            abort(400, description=f"Field '{field}' is required and cannot be empty.")
    return body

# ── Routes ───────────────────────────────────────────────────────

@app.get("/")
def root():
    """API health check + available endpoints."""
    return jsonify({
        "message": "Todo API is running.",
        "endpoints": {
            "GET  /todos":          "List all todos",
            "GET  /todos/<id>":     "Get one todo",
            "POST /todos":          "Create a todo  { title, description? }",
            "PUT  /todos/<id>":     "Update a todo  { title?, description?, completed? }",
            "DELETE /todos/<id>":   "Delete a todo",
        }
    })


@app.get("/todos")
def list_todos():
    """Return all todos, optionally filtered by ?completed=true/false."""
    items = list(todos.values())

    completed_param = request.args.get("completed")
    if completed_param is not None:
        flag = completed_param.lower() == "true"
        items = [t for t in items if t["completed"] == flag]

    # Sort newest first
    items.sort(key=lambda t: t["created_at"], reverse=True)

    return jsonify({
        "count": len(items),
        "todos": items
    }), 200


@app.get("/todos/<string:todo_id>")
def get_todo(todo_id: str):
    """Return a single todo by ID."""
    todo = get_todo_or_404(todo_id)
    return jsonify(todo), 200


@app.post("/todos")
def create_todo():
    """Create a new todo. Body: { title (required), description (optional) }"""
    body = validate_json_body("title")
    todo = _create_todo(
        title=body["title"].strip(),
        description=body.get("description", "").strip()
    )
    return jsonify(todo), 201


@app.put("/todos/<string:todo_id>")
def update_todo(todo_id: str):
    """Update an existing todo. Body: { title?, description?, completed? }"""
    todo = get_todo_or_404(todo_id)
    body = request.get_json(silent=True)
    if body is None:
        abort(400, description="Request body must be valid JSON.")

    if "title" in body:
        if not str(body["title"]).strip():
            abort(400, description="'title' cannot be empty.")
        todo["title"] = body["title"].strip()

    if "description" in body:
        todo["description"] = body["description"].strip()

    if "completed" in body:
        if not isinstance(body["completed"], bool):
            abort(400, description="'completed' must be true or false.")
        todo["completed"] = body["completed"]

    todo["updated_at"] = datetime.now(timezone.utc).isoformat()
    todos[todo_id] = todo
    return jsonify(todo), 200


@app.delete("/todos/<string:todo_id>")
def delete_todo(todo_id: str):
    """Delete a todo by ID."""
    get_todo_or_404(todo_id)
    del todos[todo_id]
    return jsonify({"message": f"Todo '{todo_id}' deleted."}), 200


# ── Error handlers ───────────────────────────────────────────────

@app.errorhandler(400)
def bad_request(e):
    return jsonify({"error": "Bad Request", "message": str(e.description)}), 400

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not Found", "message": str(e.description)}), 404

@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"error": "Method Not Allowed"}), 405


# ── Run ──────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Starting Todo API on http://localhost:5000")
    app.run(debug=True, port=5000)
