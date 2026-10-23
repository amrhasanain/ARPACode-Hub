import json
from pathlib import Path

from database import get_db, init_db


PROBLEMS_FILE = Path(__file__).resolve().parent / "problems" / "problems.json"


def import_problems():

    init_db()


    with PROBLEMS_FILE.open("r", encoding="utf-8") as file:
        problems = json.load(file)

    with get_db() as conn:
        for item in problems:
            problem = conn.execute(
                """
                INSERT INTO problems
                    (problem_id, name, difficulty, description, creator)
                OVERRIDING SYSTEM VALUE
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (problem_id) DO UPDATE SET
                    name = EXCLUDED.name,
                    difficulty = EXCLUDED.difficulty,
                    description = EXCLUDED.description,
                    creator = EXCLUDED.creator
                RETURNING problem_id
                """,
                (
                    item["id"],
                    item["name"],
                    item["difficulty"],
                    item["description"],
                    item.get("creator", "Unknown"),
                ),
            ).fetchone()

            problem_id = problem["problem_id"]

            conn.execute(
                "DELETE FROM problem_tests WHERE problem_id = %s",
                (problem_id,),
            )

            for test in item.get("tests", []):
                conn.execute(
                    """
                    INSERT INTO problem_tests
                        (problem_id, input, expected_output)
                    VALUES (%s, %s, %s)
                    """,
                    (
                        problem_id,
                        test["input"],
                        test["output"],
                    ),
                )

        conn.execute("""
            SELECT setval(
                pg_get_serial_sequence('problems', 'problem_id'),
                COALESCE((SELECT MAX(problem_id) FROM problems), 1),
                EXISTS (SELECT 1 FROM problems)
            )
        """)

    print(f"Imported {len(problems)} problems successfully.")


if __name__ == "__main__":
    import_problems()