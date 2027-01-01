"""Konkur Mistake Tracker.

A small Flask + SQLite web app for logging exam mistakes, understanding why
they happened, and scheduling reviews before the next test.
"""

from __future__ import annotations

import csv
import io
import os
import sqlite3
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from flask import Flask, Response, abort, flash, g, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATABASE = BASE_DIR / "mistakes.db"

SUBJECTS = [
    "Biology",
    "Chemistry",
    "Physics",
    "Mathematics",
    "Geology",
    "Persian Literature",
    "Arabic",
    "English",
    "Religion",
    "Other",
]

REASONS = [
    "Did not know the concept",
    "Careless mistake",
    "Ran out of time",
    "Misread the question",
    "Calculation error",
    "Forgot a formula or fact",
    "Other",
]


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        DATABASE=os.environ.get("DATABASE_PATH", str(DEFAULT_DATABASE)),
    )
    if test_config:
        app.config.update(test_config)

    def get_db() -> sqlite3.Connection:
        if "db" not in g:
            db_path = Path(app.config["DATABASE"])
            db_path.parent.mkdir(parents=True, exist_ok=True)
            g.db = sqlite3.connect(db_path)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_error: BaseException | None = None) -> None:
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db() -> None:
        db = get_db()
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS mistakes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                topic TEXT NOT NULL,
                question TEXT NOT NULL DEFAULT '',
                reason TEXT NOT NULL,
                correct_idea TEXT NOT NULL DEFAULT '',
                review_date TEXT NOT NULL,
                reviewed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        db.commit()

    with app.app_context():
        init_db()

    @app.route("/")
    def index():
        db = get_db()
        subject = request.args.get("subject", "").strip()
        reason = request.args.get("reason", "").strip()
        query = "SELECT * FROM mistakes WHERE 1 = 1"
        params: list[str] = []
        if subject:
            query += " AND subject = ?"
            params.append(subject)
        if reason:
            query += " AND reason = ?"
            params.append(reason)
        query += " ORDER BY reviewed ASC, review_date ASC, id DESC"
        mistakes = db.execute(query, params).fetchall()

        all_rows = db.execute("SELECT subject, reason, reviewed, review_date FROM mistakes").fetchall()
        today = date.today().isoformat()
        stats = {
            "total": len(all_rows),
            "open": sum(1 for row in all_rows if not row["reviewed"]),
            "due": sum(1 for row in all_rows if not row["reviewed"] and row["review_date"] <= today),
            "by_subject": Counter(row["subject"] for row in all_rows).most_common(),
            "by_reason": Counter(row["reason"] for row in all_rows).most_common(),
        }
        return render_template(
            "index.html",
            mistakes=mistakes,
            subjects=SUBJECTS,
            reasons=REASONS,
            selected_subject=subject,
            selected_reason=reason,
            stats=stats,
            today=today,
            default_review_date=(date.today() + timedelta(days=3)).isoformat(),
        )

    @app.route("/add", methods=["POST"])
    def add_mistake():
        subject = request.form.get("subject", "").strip()
        topic = request.form.get("topic", "").strip()
        question = request.form.get("question", "").strip()
        reason = request.form.get("reason", "").strip()
        correct_idea = request.form.get("correct_idea", "").strip()
        review_date = request.form.get("review_date", "").strip()

        if subject not in SUBJECTS:
            flash("Please choose a valid subject.")
            return redirect(url_for("index"))
        if reason not in REASONS:
            flash("Please choose a valid reason.")
            return redirect(url_for("index"))
        if not topic:
            flash("Topic is required.")
            return redirect(url_for("index"))
        try:
            date.fromisoformat(review_date)
        except ValueError:
            flash("Please choose a valid review date.")
            return redirect(url_for("index"))

        db = get_db()
        db.execute(
            """
            INSERT INTO mistakes (subject, topic, question, reason, correct_idea, review_date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (subject, topic, question, reason, correct_idea, review_date),
        )
        db.commit()
        flash("Mistake saved. Review it on the scheduled date.")
        return redirect(url_for("index"))

    @app.route("/mistakes/<int:mistake_id>/toggle-reviewed", methods=["POST"])
    def toggle_reviewed(mistake_id: int):
        db = get_db()
        row = db.execute("SELECT reviewed FROM mistakes WHERE id = ?", (mistake_id,)).fetchone()
        if row is None:
            abort(404)
        db.execute(
            "UPDATE mistakes SET reviewed = ? WHERE id = ?",
            (0 if row["reviewed"] else 1, mistake_id),
        )
        db.commit()
        return redirect(url_for("index"))

    @app.route("/mistakes/<int:mistake_id>/delete", methods=["POST"])
    def delete_mistake(mistake_id: int):
        db = get_db()
        cursor = db.execute("DELETE FROM mistakes WHERE id = ?", (mistake_id,))
        db.commit()
        if cursor.rowcount == 0:
            abort(404)
        flash("Mistake deleted.")
        return redirect(url_for("index"))

    @app.route("/export.csv")
    def export_csv():
        db = get_db()
        rows = db.execute(
            """
            SELECT id, subject, topic, question, reason, correct_idea,
                   review_date, reviewed, created_at
            FROM mistakes ORDER BY id
            """
        ).fetchall()
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            ["id", "subject", "topic", "question", "reason", "correct_idea", "review_date", "reviewed", "created_at"]
        )
        for row in rows:
            writer.writerow([row[key] for key in row.keys()])
        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=konkur-mistakes.csv"},
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
