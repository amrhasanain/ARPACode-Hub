import json
from pathlib import Path

PROBLEMS_FILE = Path(__file__).resolve().parent / "problems.json"

with PROBLEMS_FILE.open("r", encoding="utf-8") as file:
    problems = json.load(file)

PROBLEMS_BY_ID = {problem["id"]: problem for problem in problems}

def get_problem(problem_id):
    return PROBLEMS_BY_ID.get(problem_id)