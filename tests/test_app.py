import pytest

from app import create_app
from app.db import get_db


@pytest.fixture
def client(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-only",
            "DATABASE": str(tmp_path / "t.sqlite3"),
            "EXPORT_DIR": str(tmp_path / "exports"),
        }
    )
    with app.app_context():
        conn = get_db()
        conn.execute("INSERT INTO users (id, name, is_admin) VALUES (1, 'alice', 0)")
        conn.execute("INSERT INTO users (id, name, is_admin) VALUES (2, 'bob', 0)")
        conn.execute("INSERT INTO users (id, name, is_admin) VALUES (3, 'root', 1)")
        conn.execute("INSERT INTO api_tokens VALUES ('tok-alice', 1)")
        conn.execute("INSERT INTO api_tokens VALUES ('tok-bob', 2)")
        conn.execute("INSERT INTO api_tokens VALUES ('tok-root', 3)")
        conn.commit()
    return app.test_client()


def auth(name):
    return {"Authorization": f"Bearer tok-{name}"}


def test_requires_login(client):
    assert client.get("/orders").status_code == 401


def test_create_and_read_own_order(client):
    r = client.post("/orders", json={"item": "pen", "quantity": 2}, headers=auth("alice"))
    assert r.status_code == 201
    oid = r.get_json()["id"]
    assert client.get(f"/orders/{oid}", headers=auth("alice")).status_code == 200


def test_cannot_read_someone_elses_order(client):
    oid = client.post(
        "/orders", json={"item": "pen", "quantity": 1}, headers=auth("alice")
    ).get_json()["id"]
    assert client.get(f"/orders/{oid}", headers=auth("bob")).status_code == 403
    assert client.get(f"/orders/{oid}", headers=auth("root")).status_code == 200


def test_rejects_bad_quantity(client):
    r = client.post("/orders", json={"item": "pen", "quantity": 0}, headers=auth("alice"))
    assert r.status_code == 400


def test_pagination_pages_do_not_overlap(client):
    for i in range(5):
        client.post("/orders", json={"item": f"i{i}", "quantity": 1}, headers=auth("alice"))
    p1 = client.get("/orders?page=1&per_page=2", headers=auth("alice")).get_json()
    p2 = client.get("/orders?page=2&per_page=2", headers=auth("alice")).get_json()
    assert len(p1) == 2 and len(p2) == 2
    assert {o["id"] for o in p1}.isdisjoint({o["id"] for o in p2})


def test_admin_routes_need_admin(client):
    assert client.get("/admin/users", headers=auth("alice")).status_code == 403
    assert client.get("/admin/users", headers=auth("root")).status_code == 200


def test_export_writes_file(client, tmp_path):
    client.post("/orders", json={"item": "pen", "quantity": 1}, headers=auth("alice"))
    r = client.post("/admin/orders/export", headers=auth("root"))
    assert r.get_json() == {"exported": 1}
    assert (tmp_path / "exports" / "orders.csv").exists()
