import json
from pathlib import Path

PROBLEMS_FILE = Path(__file__).resolve().parent / "problems.json"

def get_problem(problem_id):
    with PROBLEMS_FILE.open("r", encoding="utf-8") as file:
        problems = json.load(file)

    return next(
        (problem for problem in problems if problem["id"] == problem_id),
        None
    )
