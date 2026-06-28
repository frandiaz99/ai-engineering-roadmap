# src/serializer.py
import json
import os
from datetime import datetime

def serialize_match(match: dict) -> str:
    """
    Converts a match JSON object into an embeddable narrative text.
    Example output:
    "Premier League, Matchday 22. Manchester City 3 - 1 Arsenal.
     Match played on 15/01/2025.
     Goals for City: Haaland (23'), Haaland (67'), De Bruyne (45').
     Goals for Arsenal: Saka (78'). Home win."
    """
    home = match["homeTeam"]["name"]
    away = match["awayTeam"]["name"]
    score_h = match["score"]["fullTime"]["home"]
    score_a = match["score"]["fullTime"]["away"]
    comp    = match["competition"]["name"]
    date_str = match.get("utcDate", "")[:10]

    try:
        fecha = datetime.strptime(date_str, "%Y-%m-%d").strftime("%d/%m/%Y")
    except Exception:
        fecha = date_str

    matchday = match.get("matchday", "?")

    texto = (
        f"{comp}, Matchday {matchday}. "
        f"{home} {score_h} - {score_a} {away}. "
        f"Match played on {fecha}. "
    )

    # Add goals if they are available in the payload
    goals = match.get("goals", [])
    if goals:
        home_goals = [g for g in goals if g.get("team", {}).get("name") == home]
        away_goals = [g for g in goals if g.get("team", {}).get("name") == away]

        def format_goals(glist, team):
            parts = []
            for g in glist:
                scorer = g.get("scorer", {}).get("name", "unknown")
                minute = g.get("minute", "?")
                parts.append(f"{scorer} ({minute}')")
            return f"Goals for {team}: " + ", ".join(parts) + ". "

        if home_goals: 
            texto += format_goals(home_goals, home)
        if away_goals: 
            texto += format_goals(away_goals, away)
    else:
        texto += "Goal details not available. "

    resultado = ("Home win" if score_h > score_a
                 else "Away win" if score_a > score_h
                 else "Draw")
    texto += resultado + "."
    return texto

def serialize_standing(team_standing: dict, competition: str) -> str:
    """Converts a league table row into narrative text."""
    t = team_standing
    return (
        f"{competition} — Position {t['position']}: {t['team']['name']}. "
        f"Points: {t['points']}. "
        f"Games played: {t['playedGames']} "
        f"(won {t['won']}, drawn {t['draw']}, lost {t['lost']}). "
        f"Goals for: {t['goalsFor']}, against: {t['goalsAgainst']}, "
        f"difference: {t['goalDifference']}."
    )

def serialize_scorer(scorer: dict, competition: str) -> str:
    """Converts a top scorer record into narrative text."""
    p = scorer["player"]
    team = scorer.get("team", {}).get("name", "unknown team")
    return (
        f"{competition} Top Scorer: {p['name']} ({team}). "
        f"Goals: {scorer['goals']}. "
        f"Assists: {scorer.get('assists', 0)}. "
        f"Games played: {scorer.get('playedMatches', '?')}."
    )

def serialize_all(data_dir="data/raw", out_dir="data/processed"):
    """Reads raw JSON files and generates processed text assets for embeddings."""
    os.makedirs(out_dir, exist_ok=True)
    all_texts = []

    # Matches
    for fname in ["pl_matches", "cl_matches", "laliga_matches"]:
        fpath = f"{data_dir}/{fname}.json"
        if not os.path.exists(fpath): 
            continue
        with open(fpath, encoding="utf-8") as f:
            data = json.load(f)
        for match in data.get("matches", []):
            if match.get("score", {}).get("fullTime", {}).get("home") is not None:
                all_texts.append((f"{fname}_match", serialize_match(match)))

    # Standings
    standings_path = f"{data_dir}/pl_standings.json"
    if os.path.exists(standings_path):
        with open(standings_path, encoding="utf-8") as f:
            data = json.load(f)
        comp = data.get("competition", {}).get("name", "Premier League")
        for standing_group in data.get("standings", []):
            for team in standing_group.get("table", []):
                all_texts.append(("pl_standing", serialize_standing(team, comp)))

    # Scorers
    scorers_path = f"{data_dir}/pl_scorers.json"
    if os.path.exists(scorers_path):
        with open(scorers_path, encoding="utf-8") as f:
            data = json.load(f)
        comp = data.get("competition", {}).get("name", "Premier League")
        for scorer in data.get("scorers", []):
            all_texts.append(("pl_scorer", serialize_scorer(scorer, comp)))

    # Save all processed texts
    output = [{"source": s, "text": t} for s, t in all_texts]
    with open(f"{out_dir}/all_texts.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"✓ {len(all_texts)} texts successfully serialized")
    if all_texts:
        print(f"Example:\n{all_texts[0][1]}")
    return output

if __name__ == "__main__":
    serialize_all()