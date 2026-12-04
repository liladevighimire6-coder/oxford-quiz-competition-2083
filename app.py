
from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

DATABASE = "quiz_scores.db"

HOUSES = [
    "Machhapuchhre",
    "Annapurna",
    "Dhaulagiri",
    "Sagarmatha"
]


# DATABASE SETUP
def setup_database():
    conn = sqlite3.connect(DATABASE)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            house TEXT PRIMARY KEY,
            points INTEGER DEFAULT 0
        )
    """)

    for house in HOUSES:
        conn.execute(
            "INSERT OR IGNORE INTO scores (house, points) VALUES (?, 0)",
            (house,)
        )

    conn.commit()
    conn.close()


# GET SCORES
def get_scores():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    rows = conn.execute("""
        SELECT house, points
        FROM scores
        ORDER BY points DESC, house ASC
    """).fetchall()

    conn.close()

    return [
        {"house": row["house"], "points": row["points"]}
        for row in rows
    ]


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        return render_template("dashboard.html")

    return render_template("login.html")


# DASHBOARD
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# GENERAL KNOWLEDGE
@app.route("/quiz")
def quiz():
    return render_template("quiz.html")


# IQ ROUND
@app.route("/iq")
def iq_round():
    return render_template("iq.html")


# RAPID FIRE
@app.route("/rapid-fire")
def rapid_fire():
    return render_template("rapid_fire.html")


# AUDIO VISUAL
@app.route("/audio-visual")
def audio_visual():
    return render_template("audio_visual.html")


# LEADERBOARD
@app.route("/leaderboard")
def leaderboard():
    return render_template("leaderboard.html")


# LIVE SCORES
@app.route("/api/scores")
def api_scores():
    return jsonify(get_scores())


# AWARD POINTS
@app.route("/api/award", methods=["POST"])
def award_points():
    data = request.get_json(silent=True) or {}

    house = data.get("house")

    if house not in HOUSES:
        return jsonify({"error": "Invalid house"}), 400

    conn = sqlite3.connect(DATABASE)

    conn.execute("""
        UPDATE scores
        SET points = points + 10
        WHERE house = ?
    """, (house,))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "scores": get_scores()
    })


if __name__ == "__main__":
    setup_database()
    app.run(debug=True)
