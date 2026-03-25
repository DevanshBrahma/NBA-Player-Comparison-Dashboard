from flask import Flask, render_template, request, jsonify
import os
import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from nba_api.stats.static import players
from nba_api.stats.endpoints import PlayerCareerStats, PlayerGameLog

app = Flask(__name__)

# Cache all players for fast autocomplete
ALL_PLAYERS = players.get_players()


# ---------- AUTOCOMPLETE SEARCH ----------
@app.route("/search")
def search_players():
    query = request.args.get("q", "").lower()

    print("SEARCH QUERY:", query)  # DEBUG LINE

    if len(query) < 3:
        return jsonify([])

    matches = [
        p["full_name"]
        for p in ALL_PLAYERS
        if query in p["full_name"].lower()
    ][:5]

    print("MATCHES:", matches)  # DEBUG LINE

    return jsonify(matches)



# ---------- GET PLAYER ID ----------
def get_player_id(name):
    result = players.find_players_by_full_name(name)
    return result[0]["id"] if result else None


# ---------- GET STATS ----------
def get_stats(player_id, mode="all"):
    career = PlayerCareerStats(player_id=player_id)
    df = career.get_data_frames()[0]

    if mode == "season":
        df = df.tail(1)

    games = df["GP"].sum()
    if games == 0:
        games = 1

    stats = {
        # Scoring
        "PPG": round(df["PTS"].sum() / games, 2),

        # Shooting
        "FGM": round(df["FGM"].sum() / games, 2),
        "FGA": round(df["FGA"].sum() / games, 2),
        "3PM": round(df["FG3M"].sum() / games, 2),
        "3PA": round(df["FG3A"].sum() / games, 2),
        "FTM": round(df["FTM"].sum() / games, 2),
        "FTA": round(df["FTA"].sum() / games, 2),

        # Other stats
        "RPG": round(df["REB"].sum() / games, 2),
        "APG": round(df["AST"].sum() / games, 2),
        "SPG": round(df["STL"].sum() / games, 2),
        "BPG": round(df["BLK"].sum() / games, 2),
        "TOPG": round(df["TOV"].sum() / games, 2),
    }

    return stats

    career = PlayerCareerStats(player_id=player_id)
    df = career.get_data_frames()[0]

    if mode == "season":
        df = df.tail(1)

    # total games played
    games = df["GP"].sum()

    if games == 0:
        games = 1

    stats = {
        "PPG": round(df["PTS"].sum() / games, 2),
        "RPG": round(df["REB"].sum() / games, 2),
        "APG": round(df["AST"].sum() / games, 2),
        "FG%": round(df["FG_PCT"].mean() * 100, 1),
        "3PT%": round(df["FG3_PCT"].mean() * 100, 1),
        "FT%": round(df["FT_PCT"].mean() * 100, 1),
    }

    return stats

    career = PlayerCareerStats(player_id=player_id)
    df = career.get_data_frames()[0]

    if mode == "season":
        df = df.tail(1)

    stats = {
        "Points": round(df["PTS"].mean(), 2),
        "Rebounds": round(df["REB"].mean(), 2),
        "Assists": round(df["AST"].mean(), 2),
        "FG%": round(df["FG_PCT"].mean() * 100, 1),
        "3PT%": round(df["FG3_PCT"].mean() * 100, 1),
        "FT%": round(df["FT_PCT"].mean() * 100, 1),
    }

    # ---------- MOST RECENT GAME ----------
    gamelog = PlayerGameLog(player_id=player_id)
    gdf = gamelog.get_data_frames()[0]

    if not gdf.empty:
        last = gdf.iloc[0]
        stats["Last Game PTS"] = int(last["PTS"])
        stats["Last Game REB"] = int(last["REB"])
        stats["Last Game AST"] = int(last["AST"])

    return stats


# ---------- RADAR CHART ----------
import numpy as np


import numpy as np

def create_chart(stats1, stats2, p1, p2):

    radar_keys = [
        "PPG",
        "FGM", "FGA",
        "3PM", "3PA",
        "FTM", "FTA",
        "RPG",
        "APG",
        "SPG",
        "BPG",
        "TOPG"
    ]

    max_scale = {
        "PPG": 35,
        "FGM": 12,
        "FGA": 25,
        "3PM": 6,
        "3PA": 12,
        "FTM": 10,
        "FTA": 12,
        "RPG": 15,
        "APG": 12,
        "SPG": 3,
        "BPG": 3,
        "TOPG": 5
    }

    v1 = [stats1.get(k, 0) / max_scale[k] for k in radar_keys]
    v2 = [stats2.get(k, 0) / max_scale[k] for k in radar_keys]

    v1 += v1[:1]
    v2 += v2[:1]

    angles = np.linspace(0, 2 * np.pi, len(radar_keys), endpoint=False).tolist()
    angles += angles[:1]

    plt.figure(figsize=(9, 9))
    ax = plt.subplot(111, polar=True)

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(radar_keys, fontsize=9)

    ax.set_ylim(0, 1)

    ax.plot(angles, v1, linewidth=2, label=p1)
    ax.fill(angles, v1, alpha=0.25)

    ax.plot(angles, v2, linewidth=2, label=p2)
    ax.fill(angles, v2, alpha=0.25)

    plt.legend(
        loc="center left",
        bbox_to_anchor=(1.25, 0.5),
        frameon=False
    )

    plt.savefig("static/chart.png", bbox_inches="tight")
    plt.close()


# ---------- MAIN ROUTE ----------
@app.route("/", methods=["GET", "POST"])
def index():
    stats1 = stats2 = None
    p1 = p2 = ""
    mode = "all"

    if request.method == "POST":
        p1 = request.form["player1"]
        p2 = request.form["player2"]
        mode = request.form["mode"]

        id1 = get_player_id(p1)
        id2 = get_player_id(p2)

        if id1 and id2:
            stats1 = get_stats(id1, mode)
            stats2 = get_stats(id2, mode)
            create_chart(stats1, stats2, p1, p2)

    return render_template(
        "index.html",
        stats1=stats1,
        stats2=stats2,
        p1=p1,
        p2=p2,
        mode=mode,
    )


if __name__ == "__main__":
    app.run(debug=True)
