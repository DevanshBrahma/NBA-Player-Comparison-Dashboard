
# NBA Player Comparison Dashboard

A web dashboard I built to compare NBA players side by side using live stats from the NBA API. You can search for any two players, pull their career or season averages, and see a radar chart that makes the comparison immediately visual.

## What it does

The app lets you search for players with autocomplete, then pulls their per-game stats — points, rebounds, assists, shooting splits, steals, blocks, turnovers — and plots them on a radar chart so you can see at a glance where one player dominates and where the other has the edge. You can toggle between career averages and the most recent season depending on what you're trying to compare.

## Tech stack

The backend is Python and Flask, with `nba_api` doing the heavy lifting for data fetching and Pandas handling the stat processing. The radar charts are generated server-side with Matplotlib and served as images. The frontend is plain HTML/CSS/JavaScript with AJAX calls back to Flask.

## Getting started

Clone the repo, install dependencies, and run:

```bash
git clone https://github.com/YOUR_USERNAME/nba-player-dashboard.git
cd nba-player-dashboard
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000` in your browser.

## Project structure

```
nba-player-dashboard/
├── app.py
├── requirements.txt
├── .gitignore
├── templates/
│   └── index.html
└── static/
    └── chart.png
```

## What's next

A few things I want to add: switching Matplotlib out for Plotly so the charts are interactive, pulling in player headshots and team logos, adding advanced metrics like PER and true shooting percentage, and eventually deploying it somewhere public. Mobile layout also needs work.

