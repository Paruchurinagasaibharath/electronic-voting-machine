"""
Electronic Voting Machine (Software Simulation)
--------------------------------------------------
A pure-software EVM. Voters are pre-registered (simulating voter-ID
card / biometric verification at a polling booth), each may cast
exactly one vote, and results are only revealed once the admin closes
the election — mirroring how a real EVM's results are sealed until
counting begins.

Vote secrecy: casting a vote increments a candidate's tally and marks
the voter as "has voted" — but the audit log only ever records *that*
a voter voted, never *who* they voted for, so no one (not even the
admin looking at the database) can link a voter to their choice.

Run:
    python app.py
Then open http://127.0.0.1:5000
"""

import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-production"
DB_PATH = "evm.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            party TEXT NOT NULL,
            votes INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS voters (
            voter_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            has_voted INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS election_state (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            is_open INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voter_id TEXT NOT NULL,
            timestamp TEXT NOT NULL
        );
        """
    )
    conn.execute("INSERT OR IGNORE INTO election_state (id, is_open) VALUES (1, 0)")
    conn.commit()
    conn.close()


def election_is_open(conn):
    row = conn.execute("SELECT is_open FROM election_state WHERE id = 1").fetchone()
    return bool(row["is_open"]) if row else False


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------
@app.route("/")
def dashboard():
    conn = get_db()
    is_open = election_is_open(conn)
    total_candidates = conn.execute("SELECT COUNT(*) AS c FROM candidates").fetchone()["c"]
    total_voters = conn.execute("SELECT COUNT(*) AS c FROM voters").fetchone()["c"]
    votes_cast = conn.execute("SELECT COUNT(*) AS c FROM voters WHERE has_voted = 1").fetchone()["c"]
    conn.close()
    return render_template(
        "index.html",
        is_open=is_open,
        total_candidates=total_candidates,
        total_voters=total_voters,
        votes_cast=votes_cast,
    )


# ---------------------------------------------------------------------------
# Admin: manage candidates, voters, election state
# ---------------------------------------------------------------------------
@app.route("/admin")
def admin():
    conn = get_db()
    candidates = conn.execute("SELECT * FROM candidates ORDER BY id").fetchall()
    voters = conn.execute("SELECT * FROM voters ORDER BY name").fetchall()
    is_open = election_is_open(conn)
    conn.close()
    return render_template("admin.html", candidates=candidates, voters=voters, is_open=is_open)


@app.route("/admin/candidates", methods=["POST"])
def add_candidate():
    name = request.form.get("name", "").strip()
    party = request.form.get("party", "").strip()
    if not name or not party:
        flash("Candidate name and party are required.", "error")
        return redirect(url_for("admin"))
    conn = get_db()
    conn.execute("INSERT INTO candidates (name, party) VALUES (?, ?)", (name, party))
    conn.commit()
    conn.close()
    flash(f"Candidate {name} added.", "success")
    return redirect(url_for("admin"))


@app.route("/admin/candidates/<int:candidate_id>/delete", methods=["POST"])
def delete_candidate(candidate_id):
    conn = get_db()
    conn.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))
    conn.commit()
    conn.close()
    flash("Candidate removed.", "success")
    return redirect(url_for("admin"))


@app.route("/admin/voters", methods=["POST"])
def add_voter():
    voter_id = request.form.get("voter_id", "").strip().upper()
    name = request.form.get("voter_name", "").strip()
    if not voter_id or not name:
        flash("Voter ID and name are required.", "error")
        return redirect(url_for("admin"))
    conn = get_db()
    try:
        conn.execute("INSERT INTO voters (voter_id, name) VALUES (?, ?)", (voter_id, name))
        conn.commit()
        flash(f"Voter {name} registered.", "success")
    except sqlite3.IntegrityError:
        flash("That Voter ID is already registered.", "error")
    finally:
        conn.close()
    return redirect(url_for("admin"))


@app.route("/admin/election/open", methods=["POST"])
def open_election():
    conn = get_db()
    if conn.execute("SELECT COUNT(*) AS c FROM candidates").fetchone()["c"] < 2:
        flash("Add at least 2 candidates before opening the election.", "error")
        conn.close()
        return redirect(url_for("admin"))
    conn.execute("UPDATE election_state SET is_open = 1 WHERE id = 1")
    conn.commit()
    conn.close()
    flash("Election is now open for voting.", "success")
    return redirect(url_for("admin"))


@app.route("/admin/election/close", methods=["POST"])
def close_election():
    conn = get_db()
    conn.execute("UPDATE election_state SET is_open = 0 WHERE id = 1")
    conn.commit()
    conn.close()
    flash("Election closed. Results are now available.", "success")
    return redirect(url_for("admin"))


# ---------------------------------------------------------------------------
# Voting
# ---------------------------------------------------------------------------
@app.route("/vote", methods=["GET"])
def vote_page():
    conn = get_db()
    is_open = election_is_open(conn)
    candidates = conn.execute("SELECT * FROM candidates ORDER BY id").fetchall()
    conn.close()
    return render_template("vote.html", is_open=is_open, candidates=candidates)


@app.route("/vote/verify", methods=["POST"])
def verify_voter():
    """Simulates ID-card / biometric verification at the booth."""
    voter_id = request.form.get("voter_id", "").strip().upper()
    conn = get_db()

    if not election_is_open(conn):
        conn.close()
        return jsonify({"ok": False, "message": "Voting is not currently open."}), 403

    voter = conn.execute("SELECT * FROM voters WHERE voter_id = ?", (voter_id,)).fetchone()
    conn.close()

    if not voter:
        return jsonify({"ok": False, "message": f"Voter ID {voter_id} is not registered."}), 404
    if voter["has_voted"]:
        return jsonify({"ok": False, "message": "This Voter ID has already cast a vote."}), 403

    return jsonify({"ok": True, "name": voter["name"], "voter_id": voter_id})


@app.route("/vote/cast", methods=["POST"])
def cast_vote():
    voter_id = request.form.get("voter_id", "").strip().upper()
    candidate_id = request.form.get("candidate_id", "").strip()

    conn = get_db()

    if not election_is_open(conn):
        conn.close()
        return jsonify({"ok": False, "message": "Voting is not currently open."}), 403

    voter = conn.execute("SELECT * FROM voters WHERE voter_id = ?", (voter_id,)).fetchone()
    if not voter:
        conn.close()
        return jsonify({"ok": False, "message": "Unregistered Voter ID."}), 404
    if voter["has_voted"]:
        conn.close()
        return jsonify({"ok": False, "message": "This Voter ID has already voted."}), 403

    candidate = conn.execute("SELECT * FROM candidates WHERE id = ?", (candidate_id,)).fetchone()
    if not candidate:
        conn.close()
        return jsonify({"ok": False, "message": "Invalid candidate selection."}), 400

    # Atomically: increment tally, mark voter as voted, log that a vote
    # was cast (without recording the choice against the voter).
    conn.execute("UPDATE candidates SET votes = votes + 1 WHERE id = ?", (candidate_id,))
    conn.execute("UPDATE voters SET has_voted = 1 WHERE voter_id = ?", (voter_id,))
    conn.execute(
        "INSERT INTO audit_log (voter_id, timestamp) VALUES (?, ?)",
        (voter_id, datetime.now().isoformat(timespec="seconds")),
    )
    conn.commit()
    conn.close()

    return jsonify({"ok": True, "message": "Your vote has been recorded. Thank you for voting."})


# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
@app.route("/results")
def results():
    conn = get_db()
    is_open = election_is_open(conn)
    candidates = []
    winner = None
    total_votes = 0
    if not is_open:
        candidates = conn.execute("SELECT * FROM candidates ORDER BY votes DESC").fetchall()
        total_votes = sum(c["votes"] for c in candidates)
        if candidates and total_votes > 0:
            winner = candidates[0]
    conn.close()
    return render_template(
        "results.html", is_open=is_open, candidates=candidates, winner=winner, total_votes=total_votes
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
else:
    init_db()
