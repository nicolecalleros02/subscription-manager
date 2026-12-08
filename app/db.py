import sqlite3

from flask import current_app, g


# Check if a database connection already exists in the application
def get_db():
    # If no database connection exists, create a new one
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row  # Reads columns by name instead of index
        g.db.execute("PRAGMA foreign_keys = ON")  # Allows ON DELETE CASCADE to work
    return g.db


# Close the database connection when request ends
def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# Initialize the database with the schema
def init_db():
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf-8"))

    # Keep the column checks and updates in one transaction.
    db.execute("BEGIN IMMEDIATE")
    with db:
        # Add the account-wide reminder preference to older databases.
        user_columns = {
            row["name"] for row in db.execute("PRAGMA table_info(users)")
        }
        if "notifications_enabled" not in user_columns:
            db.execute(
                "ALTER TABLE users ADD COLUMN "
                "notifications_enabled INTEGER NOT NULL DEFAULT 1"
            )

        # Add the per-subscription reminder preference to older databases.
        subscription_columns = {
            row["name"] for row in db.execute("PRAGMA table_info(subscriptions)")
        }
        if "remind_renewal" not in subscription_columns:
            db.execute(
                "ALTER TABLE subscriptions ADD COLUMN "
                "remind_renewal INTEGER NOT NULL DEFAULT 1"
            )


# Register database functions with the Flask app
def init_app(app):
    app.teardown_appcontext(close_db)