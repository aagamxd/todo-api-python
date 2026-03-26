# To-Do REST API — Python / Flask

A clean CRUD REST API built with Flask. No database needed — uses in-memory storage for simplicity (easy to swap in SQLite/PostgreSQL).

## What It Demonstrates
- RESTful API design (proper HTTP verbs + status codes)
- Input validation and error handling
- Python type hints
- Flask routing, `request`, `jsonify`, `abort`
- UUID generation and ISO timestamps

## Setup

```bash
pip install flask
python app.py
```

## Endpoints

| Method | Endpoint        | Description            |
|--------|-----------------|------------------------|
| GET    | `/todos`        | List all todos         |
| GET    | `/todos/<id>`   | Get one todo           |
| POST   | `/todos`        | Create a todo          |
| PUT    | `/todos/<id>`   | Update a todo          |
| DELETE | `/todos/<id>`   | Delete a todo          |

## Example Requests (curl)

```bash
# List all
curl http://localhost:5000/todos

# Create
curl -X POST http://localhost:5000/todos \
  -H "Content-Type: application/json" \
  -d '{"title": "Learn system design", "description": "Study distributed systems"}'

# Update (mark complete)
curl -X PUT http://localhost:5000/todos/<id> \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'

# Filter completed
curl http://localhost:5000/todos?completed=true

# Delete
curl -X DELETE http://localhost:5000/todos/<id>
```

## Project Structure
```
todo-api-python/
├── app.py          # All routes, validation, error handlers
└── requirements.txt
```
