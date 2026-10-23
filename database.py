import os

import psycopg
from psycopg.rows import dict_row


DATABASE_URL = "postgresql://neondb_owner:npg_DzXWar1xRP6F@ep-cold-bar-b9jhcpzj-pooler.c-7.eu-central-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"


def get_db():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS problems (
                problem_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                name TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                description TEXT NOT NULL,
                creator TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS problem_tests (
                test_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                problem_id INTEGER NOT NULL
                    REFERENCES problems(problem_id) ON DELETE CASCADE,
                input TEXT NOT NULL,
                expected_output TEXT NOT NULL
            )
        """)


def get_problems():
    with get_db() as conn:
        rows = conn.execute("""
            SELECT
                problem_id AS id,
                name,
                difficulty,
                description,
                creator
            FROM problems
            ORDER BY problem_id
        """).fetchall()

    return rows


def get_problem(problem_id):
    with get_db() as conn:
        problem = conn.execute("""
            SELECT
                problem_id AS id,
                name,
                difficulty,
                description,
                creator
            FROM problems
            WHERE problem_id = %s
        """, (problem_id,)).fetchone()

        if problem is None:
            return None

        tests = conn.execute("""
            SELECT input, expected_output AS output
            FROM problem_tests
            WHERE problem_id = %s
            ORDER BY test_id
        """, (problem_id,)).fetchall()

    problem["tests"] = tests
    return problem


def add_problem(name, difficulty, description, creator, tests):
    with get_db() as conn:
        problem = conn.execute("""
            INSERT INTO problems (name, difficulty, description, creator)
            VALUES (%s, %s, %s, %s)
            RETURNING problem_id AS id
        """, (name, difficulty, description, creator)).fetchone()

        problem_id = problem["id"]

        for test in tests:
            conn.execute("""
                INSERT INTO problem_tests (problem_id, input, expected_output)
                VALUES (%s, %s, %s)
            """, (problem_id, test["input"], test["output"]))

    return problem_id

def delete_problem(problem_id, creator):
    """Delete a problem only when the requester is its creator."""
    with get_db() as conn:
        deleted = conn.execute(
            """
            DELETE FROM problems
            WHERE problem_id = %s AND creator = %s
            RETURNING problem_id
            """,
            (problem_id, creator),
        ).fetchone()

    return deleted is not None
