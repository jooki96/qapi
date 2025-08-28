# qapi

**qapi** is an ultra-light wrapper around Flask designed for **rapid API prototyping**.  
It strips away boilerplate, handles argument binding for you, and normalizes responses so you can focus on the logic.

---

## ✨ Features

- **Tiny surface area:** Only a handful of decorators (`@GET`, `@POST`, `@PUT`, `@DELETE`, `@PATCH`) and `create_app()`.
- **Automatic argument binding:** Path, JSON body, form, and query params are merged automatically.
- **Type conversion:** Works with `int`, `float`, `bool`, and `str` by inspecting your function signature.
- **Smart defaults:** Dicts/lists return JSON, strings return text, tuples support `(data, status, headers)`.
- **Request injection:** Add `request` as a parameter if you need the raw Flask request.
- **No templates, no extras:** Built for quick backends and prototypes.

---

## 🚀 Installation

```bash
pip install -e .
```

This installs `qapi` in editable mode from the repo.  
(You need Flask installed — it’s listed in dependencies.)

---

## 🛠️ Quick Start

The whole point of **qapi** is that you can define an API in just a few lines.

```python
from qapi import create_app, GET, POST

@GET("/")
def hello():
    return {"hello": "world"}

@POST("/")
def echo(name: str, times: int = 1):
    return {"echo": [name] * times}

app = create_app(__name__)

if __name__ == "__main__":
    app.run(debug=True)
```

- `GET /` → `{"hello": "world"}`
- `POST /` with JSON `{"name": "Ali", "times": 3}` → `{"echo": ["Ali","Ali","Ali"]}`

---

## 📋 Todo List Example

Here’s a slightly larger demo showing how arguments bind automatically:

```python
from qapi import create_app, GET, POST, DELETE, json

TODOS = []

@GET("/todos")
def list_todos(done: bool = None):
    if done is not None:
        return {"todos": [t for t in TODOS if t["done"] is done]}
    return {"todos": TODOS}

@POST("/todos/add")
def add_todo(title: str, done: bool = False):
    item = {"id": len(TODOS) + 1, "title": title, "done": done}
    TODOS.append(item)
    return item, 201

@DELETE("/todos/<todo_id>")
def remove(todo_id: int):
    global TODOS
    before = len(TODOS)
    TODOS = [t for t in TODOS if t["id"] != todo_id]
    if len(TODOS) == before:
        return json({"error": "not found"}, 404)
    return {"ok": True}

app = create_app(__name__)
```

- `GET /todos` → List all todos  
- `POST /todos/add?title=Buy milk` → Add a todo  
- `DELETE /todos/1` → Remove by ID  

Notice: no manual `request.args.get` calls — qapi handles parameter binding.

---

## 📖 API Reference

### `create_app(name)`
Builds and returns a Flask app, registering all decorated routes.

---

### Route Decorators

- `@GET(path)`
- `@POST(path)`
- `@PUT(path)`
- `@DELETE(path)`
- `@PATCH(path)`

Arguments are bound automatically.

---

### Parameter Binding

Precedence: **path > JSON body > form > query**  

Supported types:  
- `int`  
- `float`  
- `bool` (`true`, `false`, `1`, `0`, `on`, `off`)  
- `str`  

If conversion fails, a `400` error is returned.  

Add `request` as a parameter to access Flask’s request object directly.

---

### Return Values

- `dict` / `list` → JSON response (`200`)
- `str` → Plain text response
- `(data, status)` or `(data, status, headers)` → HTTP response with custom status/headers
- `Response` → Passed through unchanged

Helper:
```python
from qapi import json
return json({"error": "not found"}, 404)
```

---

## 📄 License

MIT License — do whatever you want, attribution required.
