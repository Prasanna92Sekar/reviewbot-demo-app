import functools

from flask import abort, g, request

from .db import get_db

_USER_LOOKUP_SQL = (
    "SELECT u.id, u.name, u.is_admin FROM users u "
    "JOIN api_tokens t ON t.user_id = u.id WHERE t.token = ?"
)


def _load_user():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    token = header.removeprefix("Bearer ").strip()
    return get_db().execute(_USER_LOOKUP_SQL, (token,)).fetchone()


def login_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        user = _load_user()
        if user is None:
            abort(401)
        g.user = user
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if not g.user["is_admin"]:
            abort(403)
        return view(*args, **kwargs)

    return login_required(wrapped)
