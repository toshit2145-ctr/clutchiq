# ClutchIQ

Evidence-backed VALORANT scouting for coaches. Built for the Cloud9 x JetBrains "Sky's The Limit" Hackathon 2026, **Category 1: VALORANT Tactical Scouting, Utility Placement & Operator Profiler**.

Most scouting tools show charts. ClutchIQ shows **what a team does, how sure we are, and which rounds prove it**. Every insight links back to series IDs and round numbers, and a statistical test stops small samples from producing confident advice.

## Features

- **Site tendencies:** where a team plants on each map (sites labelled A/B/C), compared with the league average, with a binomial test, confidence level and round-level evidence. Plants are drawn on the real map image.
- **Operator profiler (sniper profiler):** which players get kills with the Operator, how that compares with the league, their best maps, and the matches that prove it.
- **Team comparison:** two teams side by side on every shared map, with notes on what to prepare for and where your own team is predictable.
- **Coach assistant:** ask questions in English or Hinglish. Answers are built only from the calculated numbers, so nothing is invented.

## How it works

1. `extract_vct_plants.py` and `extract_kills.py` stream the GRID event feeds and extract bomb plants (with player position) and kills (with weapon).
2. `cluster_vct.py` groups plant positions per map into sites with k-means.
3. `verify_labels.py` matches each cluster to the A/B/C site callouts from valorant-api.com. It only labels a map when the best match is clearly better than the alternative.
4. `main.py` (FastAPI) serves the analysis. `frontend/app` (React + TypeScript) is the dashboard.

A tendency is called **strong** only when the team differs from the league average beyond chance (binomial test, p < 0.05, at least 3 matches and a 10 point gap).

## Limitations

- Data covers VCT Americas 2025 and Masters Toronto (130 series).
- Site insights cover rounds where a plant happened, not every attack attempt.
- Operator numbers are kills, not purchases.
- Plants within a match are not fully independent, so p-values can be slightly optimistic. The 3-match rule is a partial guard.

## Data

The GRID data is licensed for this hackathon only and is **not included in this repository**. Clone the official starter repository next to this project:

```
git clone https://github.com/cloud9esports/stl-hackathon-2026-grid-starter.git
```

and place it at `data/stl-hackathon-2026-grid-starter`. The `data/` folder is git-ignored.

## Run it

Python 3.11+ and Node.js are required.

```
cd backend
python -m venv venv
venv\Scripts\activate
python -m pip install fastapi uvicorn pandas numpy scipy scikit-learn zstandard requests

python extract_vct_plants.py
python cluster_vct.py
python verify_labels.py
python extract_kills.py

python -m uvicorn main:app --reload
```

In a second terminal:

```
cd frontend/app
npm install
npm run dev
```

Open http://localhost:5173.

## JetBrains tools

(To be filled in with exactly what was used and what each tool did.)

## License

Code: MIT (see LICENSE.txt). GRID data and VALORANT assets belong to their owners. VALORANT is a trademark of Riot Games, Inc. This project is not endorsed by Riot Games.
