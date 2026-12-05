import os

from flask import Blueprint, abort, current_app, g, jsonify, request

from .auth import admin_required, login_required
from .db import get_db
from .exports import export_orders_csv

bp = Blueprint("orders", __name__)

MAX_PER_PAGE = 100


@bp.post("/orders")
@login_required
def create_order():
    data = request.get_json(silent=True) or {}
    item = data.get("item")
    quantity = data.get("quantity")
    if not isinstance(item, str) or not item.strip():
        abort(400, "item is required")
    if not isinstance(quantity, int) or not 1 <= quantity <= 1000:
        abort(400, "quantity must be an integer between 1 and 1000")

    conn = get_db()
    cur = conn.execute(
        "INSERT INTO orders (user_id, item, quantity) VALUES (?, ?, ?)",
        (g.user["id"], item.strip(), quantity),
    )
    conn.commit()
    return jsonify({"id": cur.lastrowid}), 201


@bp.get("/orders/<int:order_id>")
@login_required
def get_order(order_id):
    row = get_db().execute(
        "SELECT id, user_id, item, quantity FROM orders WHERE id = ?", (order_id,)
    ).fetchone()
    if row is None:
        abort(404)
    if row["user_id"] != g.user["id"] and not g.user["is_admin"]:
        abort(403)
    return jsonify(dict(row))


@bp.get("/orders/search")
@login_required
def search_orders():
    term = request.args.get("q", "")
    query = (
        "SELECT id, item, quantity FROM orders "
        f"WHERE user_id = {g.user['id']} AND item LIKE '%{term}%' ORDER BY id"
    )
    rows = get_db().execute(query).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.get("/orders")
@login_required
def list_orders():
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=20, type=int)
    if page < 1 or not 1 <= per_page <= MAX_PER_PAGE:
        abort(400, "invalid pagination")

    offset = (page - 1) * per_page
    rows = get_db().execute(
        "SELECT id, item, quantity FROM orders WHERE user_id = ? ORDER BY id LIMIT ? OFFSET ?",
        (g.user["id"], per_page, offset),
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.post("/admin/orders/export")
@admin_required
def export_orders():
    rows = get_db().execute(
        "SELECT id, user_id, item, quantity FROM orders ORDER BY id"
    ).fetchall()
    export_dir = current_app.config["EXPORT_DIR"]
    os.makedirs(export_dir, exist_ok=True)
    path = os.path.join(export_dir, "orders.csv")
    export_orders_csv(rows, path)
    return jsonify({"exported": len(rows)})
