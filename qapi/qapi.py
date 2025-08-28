# qapi.py
import inspect
import functools
from flask import Flask, request, jsonify, Response, make_response

__all__ = ["create_app", "route", "GET", "POST", "PUT", "PATCH", "DELETE", "json", "request"]

# -------------------------
# Route registry (deferred until create_app)
# -------------------------
_Routes = []  # list of (path, methods, func)

def route(path, methods=("GET",)):
    methods = tuple(m.upper() for m in methods)
    def decorator(func):
        _Routes.append((path, methods, func))
        return func
    return decorator

def GET(path):   return route(path, ("GET",))
def POST(path):  return route(path, ("POST",))
def PUT(path):   return route(path, ("PUT",))
def PATCH(path): return route(path, ("PATCH",))
def DELETE(path):return route(path, ("DELETE",))

# -------------------------
# App factory
# -------------------------
def create_app(name=__name__):
    app = Flask(name)
    for path, methods, func in _Routes:
        app.add_url_rule(
            path,
            endpoint=f"{func.__name__}_{'_'.join(methods)}",
            view_func=_wrap(func),
            methods=list(methods),
            strict_slashes=False,
        )
    return app

# -------------------------
# Public helper
# -------------------------
def json(data, status=200, headers=None):
    resp = make_response(jsonify(data), status)
    if headers:
        for k, v in headers.items():
            resp.headers[k] = v
    return resp

# -------------------------
# Internals
# -------------------------
def _wrap(func):
    """
    Minimal binder:
      - Merge args in this precedence: path params > JSON > form > query
      - Bind by function signature name; inject `request` if param named 'request'
      - Convert to annotated types: int/float/bool/str
      - Normalize return types: Response | (data[,status[,headers]]) | dict/list | str | other->str
    """
    sig = inspect.signature(func)
    annotations = {k: p.annotation for k, p in sig.parameters.items()}

    @functools.wraps(func)
    def view(**path_params):
        # Gather payloads
        body = request.get_json(silent=True) or {}
        form = request.form.to_dict(flat=True)
        query = request.args.to_dict(flat=True)

        # Merge (note: earlier wins)
        raw = {}
        raw.update(query)
        raw.update(form)
        raw.update(body)
        raw.update(path_params)  # path params override everything

        # Build kwargs
        kwargs = {}
        for name, param in sig.parameters.items():
            if name == "request":
                kwargs[name] = request
                continue

            if name in raw:
                try:
                    kwargs[name] = _convert(raw[name], annotations.get(name))
                except ValueError as e:
                    return json({"error": f"Invalid value for '{name}': {e}"}, 400)
            elif param.default is not inspect._empty:
                kwargs[name] = param.default
            else:
                return json({"error": f"Missing required parameter '{name}'"}, 400)

        # Call user code
        result = func(**kwargs)
        return _format(result)

    return view

def _convert(value, anno):
    if anno in (inspect._empty, None, str):
        return value
    if anno is int:
        return int(value)
    if anno is float:
        return float(value)
    if anno is bool:
        s = str(value).strip().lower()
        if s in ("1", "true", "yes", "y", "on"):  return True
        if s in ("0", "false", "no", "n", "off"): return False
        raise ValueError("expected boolean (true/false)")
    return value

def _format(result):
    if isinstance(result, Response):
        return result

    if isinstance(result, tuple):
        # (data,) | (data, status) | (data, status, headers)
        if len(result) == 1:
            (data,) = result
            return _format(data)
        if len(result) == 2:
            data, status = result
            return json(_jsonable(data), status)
        if len(result) == 3:
            data, status, headers = result
            return json(_jsonable(data), status, headers)
        return make_response(result)

    if isinstance(result, (dict, list)):
        return json(result)

    if isinstance(result, str):
        return result  # Flask will make text/html

    return str(result)

def _jsonable(data):
    return data
