import json
from pathlib import Path

PROBLEMS_FILE = Path(__file__).with_name("problems.json")

def readproblems():
    with PROBLEMS_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)