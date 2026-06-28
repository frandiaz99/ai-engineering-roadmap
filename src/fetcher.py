# src/fetcher.py
import requests, json, os, time
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.football-data.org/v4"
HEADERS  = {"X-Auth-Token": os.getenv("FOOTBALL_API_KEY")}

def fetch_and_save(endpoint: str, filename: str) -> dict:
    """
    Fetch data from the football-data.org API and save it to a JSON file.
    """
    path = f"data/raw/{filename}.json"
    os.makedirs("data/raw", exist_ok=True)

    if os.path.exists(path):
        print(f"  cache: {filename}")
        with open(path) as f:
            return json.load(f)

    resp = requests.get(f"{BASE_URL}{endpoint}", headers=HEADERS)
    resp.raise_for_status()
    data = resp.json()

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"  fetched: {filename}")
    time.sleep(6)   # respetar el rate limit: 10 req/min
    return data

def fetch_all():
    """
    Fetch all relevant data from the football-data.org API and save it to JSON files.
    """

    fetch_and_save("/competitions/WC/standings", "wc_standings")
    
    fetch_and_save("/competitions/WC/matches", "wc_matches")
    
    fetch_and_save("/competitions/WC/scorers", "wc_scorers")
    
    fetch_and_save("/competitions/WC/teams", "wc_teams")

    

if __name__ == "__main__":
    print("Fetching data...")
    fetch_all()
    print("Ready on data/raw/")