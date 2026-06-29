# src/serializer.py
import json
import os
from datetime import datetime


def serialize_match(match: dict) -> str:
    """
    Converts a match JSON object into an embeddable narrative text.
    Example output:
    "World Cup, Matchday 3. Argentina 2 - 0 Croatia.
     Match played on 15/12/2022.
     Goals for Argentina: Messi (108'). Goals for Croatia: ... Home win."
    """
    home = match.get("homeTeam", {}).get("name", "Unknown team")
    away = match.get("awayTeam", {}).get("name", "Unknown team")
    score_h = match.get("score", {}).get("fullTime", {}).get("home")
    score_a = match.get("score", {}).get("fullTime", {}).get("away")
    comp = match.get("competition", {}).get("name", "World Cup")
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

    resultado = (
        "Home win"
        if score_h is not None and score_a is not None and score_h > score_a
        else "Away win"
        if score_h is not None and score_a is not None and score_a > score_h
        else "Draw"
    )
    texto += resultado + "."
    return texto


def serialize_standing(team_standing: dict, competition: str) -> str:
    """Converts a league table row into narrative text."""
    t = team_standing
    team_name = t.get("team", {}).get("name", "Unknown team")
    return (
        f"{competition} — Position {t.get('position', '?')}: {team_name}. "
        f"Points: {t.get('points', '?')}. "
        f"Games played: {t.get('playedGames', '?')} "
        f"(won {t.get('won', '?')}, drawn {t.get('draw', '?')}, lost {t.get('lost', '?')}). "
        f"Goals for: {t.get('goalsFor', '?')}, against: {t.get('goalsAgainst', '?')}, "
        f"difference: {t.get('goalDifference', '?')}."
    )


def serialize_scorer(scorer: dict, competition: str) -> str:
    """Converts a top scorer record into narrative text."""
    p = scorer.get("player", {})
    team = scorer.get("team", {}).get("name", "unknown team")
    return (
        f"{competition} Top Scorer: {p.get('name', 'Unknown player')} ({team}). "
        f"Goals: {scorer.get('goals', '?')}. "
        f"Assists: {scorer.get('assists', 0)}. "
        f"Games played: {scorer.get('playedMatches', '?')}."
    )


def serialize_team(team: dict) -> str:
    """Converts a World Cup team record into narrative text."""
    name = team.get("name", "Unknown team")
    short_name = team.get("shortName") or team.get("tla") or ""
    area = team.get("area", {}).get("name", "")
    venue = team.get("venue", "")
    club_colors = team.get("clubColors", "")

    details = []
    if short_name:
        details.append(f"short name: {short_name}")
    if area:
        details.append(f"area: {area}")
    if venue:
        details.append(f"venue: {venue}")
    if club_colors:
        details.append(f"club colors: {club_colors}")

    detail_text = "; ".join(details) if details else "details not available"
    return f"World Cup team: {name}. {detail_text}."


def serialize_all(data_dir="data/raw", out_dir="data/processed"):
    """Reads raw JSON files and generates processed text assets for embeddings."""
    os.makedirs(out_dir, exist_ok=True)
    all_texts = []

    raw_files = {
        "matches": "wc_matches.json",
        "standings": "wc_standings.json",
        "scorers": "wc_scorers.json",
        "teams": "wc_teams.json",
    }

    for kind, filename in raw_files.items():
        fpath = os.path.join(data_dir, filename)
        if not os.path.exists(fpath):
            continue

        with open(fpath, encoding="utf-8") as f:
            data = json.load(f)

        if kind == "matches":
            for match in data.get("matches", []):
                if match.get("score", {}).get("fullTime", {}).get("home") is not None:
                    all_texts.append((f"{filename}_match", serialize_match(match)))
        elif kind == "standings":
            competition = data.get("competition", {}).get("name", "World Cup")
            for standing_group in data.get("standings", []):
                for team in standing_group.get("table", []):
                    all_texts.append(("wc_standing", serialize_standing(team, competition)))
        elif kind == "scorers":
            competition = data.get("competition", {}).get("name", "World Cup")
            for scorer in data.get("scorers", []):
                all_texts.append(("wc_scorer", serialize_scorer(scorer, competition)))
        elif kind == "teams":
            for team in data.get("teams", []):
                all_texts.append(("wc_team", serialize_team(team)))

    output = [{"source": s, "text": t} for s, t in all_texts]
    with open(os.path.join(out_dir, "all_texts.json"), "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"✓ {len(all_texts)} texts successfully serialized")
    if all_texts:
        print(f"Example:\n{all_texts[0][1]}")
    return output


if __name__ == "__main__":
    serialize_all()