from flask import Blueprint, abort, g, jsonify

from .auth import admin_required, login_required
from .db import get_db

bp = Blueprint("users", __name__)


@bp.get("/users/<int:user_id>")
@login_required
def get_user(user_id):
    if user_id != g.user["id"] and not g.user["is_admin"]:
        abort(403)
    row = get_db().execute("SELECT id, name FROM users WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        abort(404)
    return jsonify(dict(row))


@bp.get("/admin/users")
@admin_required
def list_users():
    rows = get_db().execute("SELECT id, name, is_admin FROM users ORDER BY id").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.delete("/admin/users/<int:user_id>")
@admin_required
def delete_user(user_id):
    conn = get_db()
    cur = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    if cur.rowcount == 0:
        abort(404)
    return "", 204
