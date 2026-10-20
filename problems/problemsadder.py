import json
from pathlib import Path

PROBLEMS_FILE = Path(__file__).resolve().parent / "problems.json"


def add_problem(name, difficulty, description, tests):
    with PROBLEMS_FILE.open("r", encoding="utf-8") as file:
        problems = json.load(file)

    new_id = max(
        (problem["id"] for problem in problems),
        default=0
    ) + 1

    problems.append({
        "id": new_id,
        "name": name,
        "difficulty": difficulty,
        "description": description,
        "tests": tests
    })

    with PROBLEMS_FILE.open("w", encoding="utf-8") as file:
        json.dump(problems, file, ensure_ascii=False, indent=4)

    return new_id

tests = [
    {"input": "2 3\n", "output": "5\n"},
    {"input": "10 7\n", "output": "17\n"}
]

problem_id = add_problem(
    "A + B",
    "Easy",
    "Read two numbers and print their sum.",
    tests
)