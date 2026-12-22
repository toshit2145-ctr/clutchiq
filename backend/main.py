from pathlib import Path

import pandas as pd
import requests as http
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from scipy.stats import binomtest

app = FastAPI(title="ClutchIQ")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = Path(__file__).parent.parent / "data"
df = pd.read_csv(DATA_DIR / "vct_plants_sites.csv").dropna(subset=["site"])

# S1/S2/S3 cluster ko asli site naam (A/B/C) do
labels = pd.read_csv(DATA_DIR / "site_labels.csv")
labels = labels[labels["verified"]][["map", "site", "label"]]
df = df.merge(labels, on=["map", "site"], how="inner")
df["cluster"] = df["site"]
df["site"] = df["label"]

# Kills data (Operator profiler ke liye)
kills = pd.read_csv(DATA_DIR / "vct_kills.csv")
LEAGUE_OP_SHARE = float((kills["weapon"] == "operator").mean())

# (series_id, team) -> opponent ka naam
opp_lookup = {
    (int(s), t): o
    for s, t, o in zip(df["series_id"], df["team"], df["opponent"])
}

# Poori league mein har map pe har site ka share (comparison ke liye)
league_share = (
    df.groupby("map")["site"].value_counts(normalize=True).rename("share").reset_index()
)


def league_pct(map_name: str, site: str) -> float:
    row = league_share[(league_share["map"] == map_name) & (league_share["site"] == site)]
    return round(float(row["share"].iloc[0]) * 100, 1) if len(row) else 0.0


def confidence_level(n_plants: int, n_matches: int) -> str:
    if n_plants >= 30 and n_matches >= 5:
        return "High"
    if n_plants >= 15 and n_matches >= 3:
        return "Medium"
    return "Low"


def build_report(team: str, map_name: str):
    d = df[(df["team"] == team) & (df["map"] == map_name)]
    if d.empty:
        return None

    n = len(d)
    matches = int(d["series_id"].nunique())
    counts = d["site"].value_counts()
    top_site = counts.index[0]
    k = int(counts.iloc[0])
    share = k / n * 100
    league_top = league_pct(map_name, top_site)
    lift = round(share - league_top, 1)

    # Kya ye team league average se sach mein alag hai? (binomial test)
    p_value = float(binomtest(k, n, league_top / 100, alternative="greater").pvalue)
    strong = bool(p_value < 0.05 and lift >= 10 and matches >= 3)

    distribution = [
        {
            "site": s,
            "plants": int(c),
            "share_percent": round(c / n * 100, 1),
            "league_share_percent": league_pct(map_name, s),
        }
        for s, c in counts.items()
    ]

    evidence = (
        d[d["site"] == top_site][["series_id", "round", "opponent", "event", "occurred_at"]]
        .sort_values(["series_id", "round"])
        .fillna("")
        .to_dict("records")
    )

    if strong:
        pattern = (
            f"{team} plants on site {top_site} in {round(share)}% of its plants on "
            f"{map_name} (league average: {league_top}%)"
        )
        implication = (
            f"Expect site {top_site} more often than a typical team: prepare utility and "
            f"anchor setups there, but keep a rotation plan for the other site(s)."
        )
    else:
        pattern = (
            f"No statistically strong site preference for {team} on {map_name}: "
            f"site {top_site} at {round(share)}% vs league average {league_top}%"
        )
        implication = (
            "Their site choice is close to the league norm or the sample is too small "
            "to be sure, so avoid over-committing to one site."
        )

    return {
        "team": team,
        "map": map_name,
        "pattern": pattern,
        "strong_tendency": strong,
        "top_site": top_site,
        "share_percent": round(share, 1),
        "league_share_percent": league_top,
        "difference_vs_league": lift,
        "p_value": round(p_value, 4),
        "plants_analysed": n,
        "plants_supporting": k,
        "matches_analysed": matches,
        "confidence": confidence_level(n, matches),
        "distribution": distribution,
        "evidence": evidence,
        "coaching_implication": implication,
    }


@app.get("/")
def home():
    return {"message": "ClutchIQ backend running"}


@app.get("/api/teams")
def teams(min_plants: int = 50):
    g = df.groupby("team").agg(plants=("round", "size"), matches=("series_id", "nunique"))
    g = g[g["plants"] >= min_plants].sort_values("plants", ascending=False)
    return [
        {"team": t, "plants": int(r.plants), "matches": int(r.matches)}
        for t, r in g.iterrows()
    ]


@app.get("/api/maps")
def maps(team: str):
    d = df[df["team"] == team]
    g = d.groupby("map").agg(plants=("round", "size"), matches=("series_id", "nunique"))
    g = g.sort_values("plants", ascending=False)
    return [
        {"map": m, "plants": int(r.plants), "matches": int(r.matches)}
        for m, r in g.iterrows()
    ]


@app.get("/api/tendencies")
def tendencies(team: str, map_name: str):
    report = build_report(team, map_name)
    if report is None:
        raise HTTPException(status_code=404, detail="Is team + map ka data nahi mila")
    return report


@app.get("/api/overview")
def overview(team: str):
    d = df[df["team"] == team]
    if d.empty:
        raise HTTPException(status_code=404, detail="Team nahi mili")
    rows = []
    for m in d["map"].unique():
        r = build_report(team, m)
        rows.append({
            "map": m,
            "top_site": r["top_site"],
            "share_percent": r["share_percent"],
            "league_share_percent": r["league_share_percent"],
            "strong_tendency": r["strong_tendency"],
            "p_value": r["p_value"],
            "plants_analysed": r["plants_analysed"],
            "matches_analysed": r["matches_analysed"],
            "confidence": r["confidence"],
        })
    rows.sort(key=lambda x: (x["strong_tendency"], x["plants_analysed"]), reverse=True)
    return {
        "team": team,
        "total_plants": len(d),
        "total_matches": int(d["series_id"].nunique()),
        "maps": rows,
    }


_map_cache = {}


def get_map_info():
    if not _map_cache:
        data = http.get("https://valorant-api.com/v1/maps", timeout=30).json()["data"]
        for m in data:
            _map_cache[m["displayName"].lower()] = m
    return _map_cache


@app.get("/api/plants")
def plants(team: str, map_name: str):
    d = df[(df["team"] == team) & (df["map"] == map_name)]
    if d.empty:
        raise HTTPException(status_code=404, detail="Is team + map ka data nahi mila")
    info = get_map_info().get(map_name)
    if info is None:
        raise HTTPException(status_code=404, detail="Map ki image info nahi mili")

    px = d["y"] * info["xMultiplier"] + info["xScalarToAdd"]
    py = d["x"] * info["yMultiplier"] + info["yScalarToAdd"]
    d = d.fillna("")
    points = [
        {
            "x": round(float(a), 4),
            "y": round(float(b), 4),
            "site": s,
            "round": int(r),
            "series_id": int(sid),
            "opponent": str(o),
        }
        for a, b, s, r, sid, o in zip(
            px, py, d["site"], d["round"], d["series_id"], d["opponent"]
        )
    ]
    return {"map": map_name, "image": info["displayIcon"], "points": points}


@app.get("/api/operators")
def operators(team: str, min_kills: int = 100):
    d = kills[kills["team"] == team]
    if d.empty:
        raise HTTPException(status_code=404, detail="Is team ki kills ka data nahi mila")

    players = []
    for player, g in d.groupby("player"):
        n = len(g)
        if n < min_kills:
            continue
        op = g[g["weapon"] == "operator"]
        k = len(op)
        share = k / n * 100
        op_matches = int(op["series_id"].nunique())
        p_value = float(binomtest(k, n, LEAGUE_OP_SHARE, alternative="greater").pvalue)
        specialist = bool(k >= 15 and op_matches >= 3 and p_value < 0.05)

        top_maps = []
        if k:
            by_map = op.groupby("map").size().sort_values(ascending=False).head(3)
            for m, c in by_map.items():
                top_maps.append({
                    "map": m,
                    "operator_kills": int(c),
                    "kills_on_map": int((g["map"] == m).sum()),
                })

        evidence = []
        if k:
            per_series = op.groupby("series_id").size().sort_values(ascending=False)
            for sid, c in per_series.items():
                evidence.append({
                    "series_id": int(sid),
                    "opponent": opp_lookup.get((int(sid), team), ""),
                    "operator_kills": int(c),
                })

        players.append({
            "player": player,
            "kills": int(n),
            "operator_kills": int(k),
            "operator_share_percent": round(share, 1),
            "matches": int(g["series_id"].nunique()),
            "matches_with_operator": op_matches,
            "p_value": round(p_value, 4),
            "specialist": specialist,
            "top_maps": top_maps,
            "evidence": evidence,
        })

    players.sort(key=lambda x: x["operator_kills"], reverse=True)
    return {
        "team": team,
        "league_operator_share_percent": round(LEAGUE_OP_SHARE * 100, 2),
        "players": players,
    }

@app.get("/api/compare")
def compare(team_a: str, team_b: str):
    if team_a == team_b:
        raise HTTPException(status_code=400, detail="Do alag teams chuno")
    maps_a = set(df[df["team"] == team_a]["map"])
    maps_b = set(df[df["team"] == team_b]["map"])
    common = sorted(maps_a & maps_b)
    if not common:
        raise HTTPException(status_code=404, detail="In dono teams ka koi common map nahi mila")

    out = []
    for m in common:
        ra = build_report(team_a, m)
        rb = build_report(team_b, m)
        sa = {x["site"]: x["share_percent"] for x in ra["distribution"]}
        sb = {x["site"]: x["share_percent"] for x in rb["distribution"]}
        sites = sorted(set(sa) | set(sb))

        notes = []
        if rb["strong_tendency"]:
            notes.append(
                f"{team_b} strongly favours site {rb['top_site']} "
                f"({rb['share_percent']}% vs league {rb['league_share_percent']}%): "
                f"stack utility and anchors there."
            )
        else:
            notes.append(
                f"{team_b} shows no reliable site preference on {m}: prepare for both sites."
            )
        if ra["strong_tendency"]:
            notes.append(
                f"{team_a} is predictable on site {ra['top_site']} "
                f"({ra['share_percent']}% vs league {ra['league_share_percent']}%): "
                f"consider mixing up the default."
            )

        out.append({
            "map": m,
            "sites": [
                {
                    "site": s,
                    "team_a_percent": sa.get(s, 0.0),
                    "team_b_percent": sb.get(s, 0.0),
                    "league_percent": league_pct(m, s),
                }
                for s in sites
            ],
            "team_a": {
                "plants": ra["plants_analysed"],
                "matches": ra["matches_analysed"],
                "confidence": ra["confidence"],
                "strong": ra["strong_tendency"],
            },
            "team_b": {
                "plants": rb["plants_analysed"],
                "matches": rb["matches_analysed"],
                "confidence": rb["confidence"],
                "strong": rb["strong_tendency"],
            },
            "notes": notes,
        })

    out.sort(key=lambda x: min(x["team_a"]["plants"], x["team_b"]["plants"]), reverse=True)
    return {"team_a": team_a, "team_b": team_b, "maps": out}

import re

_teams_set = set(df["team"].unique())
_maps_list = sorted(df["map"].unique())
_stop_first = {"team", "evil", "paper", "gen", "los", "the", "100"}

TEAM_KEYS = {}
for _t in _teams_set:
    _base = re.sub(r"\s*\(\d+\)", "", _t).lower().strip()
    TEAM_KEYS[_base] = _t
    _parts = _base.split()
    if len(_parts) > 1 and len(_parts[0]) >= 2 and _parts[0] not in _stop_first:
        TEAM_KEYS.setdefault(_parts[0], _t)
for _alias, _target in {
    "c9": "Cloud9", "sen": "Sentinels", "sentinel": "Sentinels", "100t": "100 Thieves",
    "eg": "Evil Geniuses", "kru": "KRÜ Esports", "leviatan": "Leviatán Esports",
    "lev": "Leviatán Esports", "prx": "Paper Rex", "pr": "Paper Rex", "2g": "2GAME eSports",
}.items():
    if _target in _teams_set:
        TEAM_KEYS.setdefault(_alias, _target)


def tl(lang, en, hi):
    return en if lang == "en" else hi


def _find_teams(q):
    ql = q.lower()
    taken, found = [], []
    for key in sorted(TEAM_KEYS, key=len, reverse=True):
        m = re.search(r"(?<!\w)" + re.escape(key) + r"(?!\w)", ql)
        if not m:
            continue
        s, e = m.span()
        if any(s < te and e > ts for ts, te in taken):
            continue
        taken.append((s, e))
        found.append((s, TEAM_KEYS[key]))
    found.sort()
    out = []
    for _, t in found:
        if t not in out:
            out.append(t)
    return out


def _find_map(q):
    ql = q.lower()
    for m in _maps_list:
        if re.search(r"(?<!\w)" + re.escape(m) + r"(?!\w)", ql):
            return m
    return None


def _ptxt(p):
    return "p < 0.0001" if p < 0.0001 else f"p = {p}"


def _site_answer(team, map_name, lang):
    r = build_report(team, map_name)
    if r is None:
        return (tl(lang, f"No data for {team} on {map_name}.",
                   f"{team} ka {map_name} pe data nahi mila."), [])
    top = r["top_site"]
    share = r["share_percent"]
    league = r["league_share_percent"]
    n = r["plants_analysed"]
    m = r["matches_analysed"]
    conf = r["confidence"]
    pt = _ptxt(r["p_value"])
    if lang == "en":
        text = (f"{team} on {map_name}: site {top} in {share}% of plants "
                f"(league average {league}%), from {n} plants over {m} matches. "
                f"Confidence: {conf}. ")
        if r["strong_tendency"]:
            text += (f"This is a statistically strong tendency ({pt}). Expect site {top} more often "
                     f"than a typical team: prepare utility and anchors there, but keep a rotation plan.")
        else:
            text += "This is not clearly different from the league average, so don't over-commit to one site."
        if conf == "Low":
            text += " The sample is small, so treat this as a rough guide."
    else:
        text = (f"{team} {map_name} pe {n} plants ({m} matches) mein se {share}% site {top} pe karta hai "
                f"(league average {league}%). Confidence: {conf}. ")
        if r["strong_tendency"]:
            text += (f"Ye statistically strong tendency hai ({pt}). Site {top} pe utility aur anchor "
                     f"ready rakho, lekin rotation plan bhi rakho.")
        else:
            text += "Ye league average se clearly alag nahi hai, isliye ek hi site pe zyada commit mat karo."
        if conf == "Low":
            text += " Sample chhota hai, ise sirf rough guide samjho."
    ev = [f"Series {e['series_id']} · Round {e['round']} · vs {e['opponent']}" for e in r["evidence"][:8]]
    extra = len(r["evidence"]) - 8
    if extra > 0:
        ev.append(tl(lang, f"... and {extra} more", f"... aur {extra} aur"))
    return text, ev


def _overview_answer(team, lang):
    d = overview(team)
    strong = [m for m in d["maps"] if m["strong_tendency"]]
    tm = d["total_matches"]
    tp = d["total_plants"]
    if strong:
        parts = [f"{m['map']} site {m['top_site']} ({m['share_percent']}% vs league {m['league_share_percent']}%)"
                 for m in strong]
        joined = "; ".join(parts)
        text = tl(
            lang,
            f"{team}: {tm} matches and {tp} plants analysed. Strong site tendencies: {joined}. "
            f"Ask about a specific map for the evidence.",
            f"{team}: {tm} matches aur {tp} plants analyse hue. Strong site tendencies: {joined}. "
            f"Evidence ke liye kisi map ka naam pooch lo.",
        )
    else:
        text = tl(
            lang,
            f"{team}: {tm} matches and {tp} plants analysed. No statistically strong site tendency "
            f"found, so prepare for both sites on every map.",
            f"{team}: {tm} matches aur {tp} plants analyse hue. Koi statistically strong site tendency "
            f"nahi mili, isliye har map pe dono sites ke liye ready raho.",
        )
    ev = [f"{m['map']}: {m['plants_analysed']} plants, {m['matches_analysed']} matches, "
          f"{_ptxt(m['p_value'])}" for m in d["maps"][:8]]
    return text, ev


def _operator_answer(team, lang):
    try:
        ops = operators(team)
    except HTTPException:
        return (tl(lang, f"No kill data for {team}.", f"{team} ka kills ka data nahi mila."), [])
    league = ops["league_operator_share_percent"]
    specs = [p for p in ops["players"] if p["specialist"]]
    if specs:
        parts = []
        for p in specs:
            maps_txt = ", ".join(m["map"] for m in p["top_maps"])
            parts.append(f"{p['player']}: {p['operator_kills']} Operator kills "
                         f"({p['operator_share_percent']}% of kills vs league {league}%), best maps {maps_txt}")
        joined = "; ".join(parts)
        text = tl(
            lang,
            f"Operator specialists for {team}: {joined}. These are kills, not purchases.",
            f"{team} ke Operator specialists: {joined}. Ye kills hain, purchases nahi.",
        )
    else:
        text = tl(
            lang,
            f"No player on {team} shows a clear Operator pattern (league Operator kill share is {league}%).",
            f"{team} ke kisi player ka clear Operator pattern nahi hai (league Operator kill share {league}%).",
        )
    ev = []
    for p in specs:
        for e in p["evidence"][:6]:
            ev.append(f"{p['player']} · Series {e['series_id']} · vs {e['opponent'] or 'n/a'} · "
                      f"{e['operator_kills']} kills")
    return text, ev


def _tend_line(team, r, lang):
    top, share, league, mp = r["top_site"], r["share_percent"], r["league_share_percent"], r["map"]
    if r["strong_tendency"]:
        return tl(lang,
                  f"{team} strongly favours site {top} on {mp} ({share}% vs league {league}%).",
                  f"{team} {mp} pe site {top} ko clearly zyada prefer karta hai ({share}% vs league {league}%).")
    return tl(lang,
              f"{team} shows no reliable site preference on {mp} (site {top} at {share}% vs league {league}%).",
              f"{team} ka {mp} pe koi pakka site preference nahi dikhta (site {top} {share}%, league {league}%).")


def _compare_answer(a, b, map_name, lang):
    common = sorted(set(df[df["team"] == a]["map"]) & set(df[df["team"] == b]["map"]))
    maps_to_use = ([map_name] if map_name in common else []) if map_name else common
    if not maps_to_use:
        return (tl(lang, f"No common map data for {a} and {b}.",
                   f"{a} aur {b} ka koi common map data nahi mila."), [])
    lines, ev = [], []
    for m in maps_to_use:
        ra, rb = build_report(a, m), build_report(b, m)
        if map_name or ra["strong_tendency"] or rb["strong_tendency"]:
            lines.append(_tend_line(a, ra, lang))
            lines.append(_tend_line(b, rb, lang))
            for t, r in ((a, ra), (b, rb)):
                if r["plants_analysed"] < 15 or r["matches_analysed"] < 3:
                    lines.append(tl(lang,
                                    f"Small sample for {t} on {m}: treat as a rough guide.",
                                    f"{t} ka {m} pe sample chhota hai: ise rough guide samjho."))
            ev.append(f"{m}: {a} {ra['plants_analysed']} plants / {ra['matches_analysed']} matches, "
                      f"{b} {rb['plants_analysed']} plants / {rb['matches_analysed']} matches")
    if not lines:
        return (tl(lang,
                   f"Neither {a} nor {b} shows a statistically strong site tendency on their common maps.",
                   f"{a} aur {b} dono ki common maps pe koi statistically strong site tendency nahi hai."), [])
    return " ".join(lines), ev


@app.get("/api/ask")
def ask(question: str, lang: str = "en"):
    lang = "hi" if lang == "hi" else "en"
    q = question.strip()[:300]
    teams_found = _find_teams(q)
    map_name = _find_map(q)
    ql = q.lower()
    is_op = any(w in ql for w in ("operator", "sniper", "awp"))

    if len(teams_found) >= 2:
        text, ev = _compare_answer(teams_found[0], teams_found[1], map_name, lang)
    elif teams_found and is_op:
        text, ev = _operator_answer(teams_found[0], lang)
    elif teams_found and map_name:
        text, ev = _site_answer(teams_found[0], map_name, lang)
    elif teams_found:
        text, ev = _overview_answer(teams_found[0], lang)
    else:
        text = tl(
            lang,
            "I could not find a team in your question. Try: 'Where does G2 Esports plant on Haven?', "
            "'Who is the Operator player for MIBR?' or 'Compare Cloud9 vs G2 on Haven'.",
            "Tumhare sawaal mein mujhe koi team nahi mili. Aise try karo: 'G2 Haven pe kahan plant karta hai?', "
            "'MIBR ka Operator player kaun hai?' ya 'Cloud9 vs G2 Haven pe compare karo'.",
        )
        ev = []
    return {"answer": text, "evidence": ev, "lang": lang}