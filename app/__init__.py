import os

from flask import Flask

from . import db, orders, users


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=os.environ.get("DEMO_DB", "demo.sqlite3"),
        SECRET_KEY=os.environ.get("DEMO_SECRET_KEY"),
        EXPORT_DIR=os.environ.get("DEMO_EXPORT_DIR", "exports"),
    )
    if test_config:
        app.config.update(test_config)
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("DEMO_SECRET_KEY must be set")

    app.teardown_appcontext(db.close_db)
    with app.app_context():
        db.init_db()

    app.register_blueprint(users.bp)
    app.register_blueprint(orders.bp)
    return app
