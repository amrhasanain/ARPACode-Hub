import os
from dotenv import load_dotenv
import psycopg
from psycopg.rows import dict_row

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("Set DATABASE_URL in the environment or .env file")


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
                creator TEXT NOT NULL,
                time_limit_seconds DOUBLE PRECISION NOT NULL DEFAULT 1.5,
                visibility TEXT NOT NULL DEFAULT 'public'
                    CHECK (visibility IN ('public', 'hidden'))
            )
        """)

        conn.execute("""
            ALTER TABLE problems
            ADD COLUMN IF NOT EXISTS time_limit_seconds
            DOUBLE PRECISION NOT NULL DEFAULT 1.5
        """)

        conn.execute("""
            ALTER TABLE problems
            ADD COLUMN IF NOT EXISTS visibility TEXT NOT NULL DEFAULT 'public'
                CHECK (visibility IN ('public', 'hidden'))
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

        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_roles (
                user_id INTEGER PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
                role TEXT NOT NULL DEFAULT 'user'
                    CHECK (role IN ('user', 'super_admin', 'contest_admin')),
                granted_by INTEGER REFERENCES users(user_id) ON DELETE SET NULL,
                granted_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)

        conn.execute("""
            ALTER TABLE user_roles ALTER COLUMN role SET DEFAULT 'user'
        """)
        conn.execute("""
            ALTER TABLE user_roles DROP CONSTRAINT IF EXISTS user_roles_role_check
        """)
        conn.execute("""
            ALTER TABLE user_roles ADD CONSTRAINT user_roles_role_check
            CHECK (role IN ('user', 'super_admin', 'contest_admin'))
        """)
        conn.execute("""
            INSERT INTO user_roles (user_id, role)
            SELECT user_id, 'user' FROM users
            ON CONFLICT (user_id) DO NOTHING
        """)

        # Grant the root role to the existing TheArch account on every initialization.
        conn.execute("""
            INSERT INTO user_roles (user_id, role)
            SELECT user_id, 'super_admin'
            FROM users
            WHERE username = 'TheArch'
            ON CONFLICT (user_id) DO UPDATE SET role = 'super_admin'
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS contests (
                contest_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                starts_at TIMESTAMPTZ NOT NULL,
                duration_minutes INTEGER NOT NULL CHECK (duration_minutes BETWEEN 1 AND 1440),
                created_by INTEGER NOT NULL REFERENCES users(user_id),
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS contest_problems (
                contest_id INTEGER NOT NULL REFERENCES contests(contest_id) ON DELETE CASCADE,
                problem_id INTEGER NOT NULL REFERENCES problems(problem_id) ON DELETE RESTRICT,
                points INTEGER NOT NULL DEFAULT 100 CHECK (points > 0),
                position INTEGER NOT NULL,
                PRIMARY KEY (contest_id, problem_id),
                UNIQUE (contest_id, position)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS contest_participants (
                contest_id INTEGER NOT NULL REFERENCES contests(contest_id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                joined_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                PRIMARY KEY (contest_id, user_id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS contest_submissions (
                submission_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                contest_id INTEGER NOT NULL,
                problem_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                language TEXT NOT NULL,
                code TEXT NOT NULL,
                verdict TEXT NOT NULL,
                runtime_seconds DOUBLE PRECISION,
                submitted_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                FOREIGN KEY (contest_id, problem_id)
                    REFERENCES contest_problems(contest_id, problem_id) ON DELETE CASCADE
            )
        """)


def get_problems(username=None, include_hidden=False):
    with get_db() as conn:
        visibility_filter = "" if include_hidden else "WHERE visibility = 'public' OR creator = %s"
        params = () if include_hidden else (username,)
        rows = conn.execute(f"""
            SELECT
                problem_id AS id,
                name,
                difficulty,
                description,
                creator,
                time_limit_seconds,
                visibility
            FROM problems
            {visibility_filter}
            ORDER BY problem_id
        """, params).fetchall()

    return rows


def get_problem(problem_id):
    with get_db() as conn:
        problem = conn.execute("""
            SELECT
                problem_id AS id,
                name,
                difficulty,
                description,
                creator,
                time_limit_seconds,
                visibility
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


def add_problem(
    name, difficulty, description, creator, tests,
    time_limit_seconds=1.5, visibility="public",
):
    if visibility not in {"public", "hidden"}:
        raise ValueError("Problem visibility must be public or hidden.")
    with get_db() as conn:
        problem = conn.execute("""
            INSERT INTO problems
                (name, difficulty, description, creator, time_limit_seconds, visibility)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING problem_id AS id
        """, (
            name, difficulty, description, creator, time_limit_seconds, visibility,
        )).fetchone()

        problem_id = problem["id"]

        for test in tests:
            conn.execute("""
                INSERT INTO problem_tests (problem_id, input, expected_output)
                VALUES (%s, %s, %s)
            """, (problem_id, test["input"], test["output"]))

    return problem_id


def update_problem(
    problem_id, name, difficulty, description, actor, tests,
    time_limit_seconds=1.5, visibility="public",
):
    if visibility not in {"public", "hidden"}:
        return "invalid_visibility"

    with get_db() as conn:
        access = conn.execute("""
            SELECT p.creator,
                   COALESCE(r.role, 'user') AS role,
                   EXISTS (
                       SELECT 1 FROM contest_problems cp
                       JOIN contests c ON c.contest_id = cp.contest_id
                       WHERE cp.problem_id = p.problem_id
                         AND NOW() >= c.starts_at
                         AND NOW() < c.starts_at + c.duration_minutes * INTERVAL '1 minute'
                   ) AS contest_live,
                   EXISTS (
                       SELECT 1 FROM contest_problems cp
                       JOIN contests c ON c.contest_id = cp.contest_id
                       WHERE cp.problem_id = p.problem_id AND c.starts_at > NOW()
                   ) AS contest_upcoming
            FROM problems p
            LEFT JOIN users u ON u.username = %s
            LEFT JOIN user_roles r ON r.user_id = u.user_id
            WHERE p.problem_id = %s
        """, (actor, problem_id)).fetchone()
        if access is None:
            return "not_found"
        if access["creator"] != actor and access["role"] not in {
            "super_admin", "contest_admin",
        }:
            return "forbidden"
        if access["contest_live"]:
            return "contest_live"
        if visibility == "public" and access["contest_upcoming"]:
            return "contest_not_started"

        conn.execute("""
            UPDATE problems
            SET name = %s, difficulty = %s, description = %s,
                time_limit_seconds = %s, visibility = %s
            WHERE problem_id = %s
        """, (name, difficulty, description, time_limit_seconds, visibility, problem_id))
        conn.execute("DELETE FROM problem_tests WHERE problem_id = %s", (problem_id,))
        for test in tests:
            conn.execute("""
                INSERT INTO problem_tests (problem_id, input, expected_output)
                VALUES (%s, %s, %s)
            """, (problem_id, test["input"], test["output"]))
    return "updated"


def is_problem_in_live_contest(problem_id):
    with get_db() as conn:
        row = conn.execute("""
            SELECT EXISTS (
                SELECT 1 FROM contest_problems cp
                JOIN contests c ON c.contest_id = cp.contest_id
                WHERE cp.problem_id = %s
                  AND NOW() >= c.starts_at
                  AND NOW() < c.starts_at + c.duration_minutes * INTERVAL '1 minute'
            ) AS is_live
        """, (problem_id,)).fetchone()
    return bool(row and row["is_live"])


def set_problem_visibility(problem_id, visibility, username):
    """Change a problem's visibility for its creator or a contest admin."""
    if visibility not in {"public", "hidden"}:
        return "invalid_visibility"

    with get_db() as conn:
        problem = conn.execute("""
            SELECT p.creator,
                   EXISTS (
                       SELECT 1
                       FROM contest_problems cp
                       JOIN contests c ON c.contest_id = cp.contest_id
                       WHERE cp.problem_id = p.problem_id AND c.starts_at > NOW()
                   ) AS has_upcoming_contest,
                   COALESCE(r.role, 'user') AS role
            FROM problems p
            LEFT JOIN users u ON u.username = %s
            LEFT JOIN user_roles r ON r.user_id = u.user_id
            WHERE p.problem_id = %s
        """, (username, problem_id)).fetchone()
        if problem is None:
            return "not_found"
        if problem["creator"] != username and problem["role"] not in {
            "super_admin", "contest_admin",
        }:
            return "forbidden"
        if visibility == "public" and problem["has_upcoming_contest"]:
            return "contest_not_started"

        conn.execute(
            "UPDATE problems SET visibility = %s WHERE problem_id = %s",
            (visibility, problem_id),
        )
    return "updated"

def delete_problem(problem_id, creator):
    """Delete an unassigned problem owned by creator; preserve contest references."""
    try:
        with get_db() as conn:
            owned = conn.execute(
                "SELECT 1 FROM problems WHERE problem_id = %s AND creator = %s",
                (problem_id, creator),
            ).fetchone()
            if owned is None:
                return "not_found"

            assigned = conn.execute(
                "SELECT 1 FROM contest_problems WHERE problem_id = %s LIMIT 1",
                (problem_id,),
            ).fetchone()
            if assigned is not None:
                return "in_use"

            deleted = conn.execute(
                "DELETE FROM problems WHERE problem_id = %s AND creator = %s RETURNING problem_id",
                (problem_id, creator),
            ).fetchone()
        return "deleted" if deleted is not None else "not_found"
    except psycopg.errors.ForeignKeyViolation:
        # A contest may have linked this problem between the check and DELETE.
        return "in_use"


def get_user_role(username):
    if not username:
        return None
    with get_db() as conn:
        row = conn.execute("""
            SELECT role
            FROM user_roles r
            JOIN users u ON u.user_id = r.user_id
            WHERE u.username = %s
        """, (username,)).fetchone()
    return row["role"] if row else "user"


def list_contest_admins():
    with get_db() as conn:
        return conn.execute("""
            SELECT u.user_id, u.username, r.granted_at
            FROM user_roles r
            JOIN users u ON u.user_id = r.user_id
            WHERE r.role = 'contest_admin'
            ORDER BY u.username
        """).fetchall()


def add_contest_admin(username, granted_by_username):
    with get_db() as conn:
        grantor = conn.execute("""
            SELECT u.user_id
            FROM users u JOIN user_roles r ON r.user_id = u.user_id
            WHERE u.username = %s AND r.role = 'super_admin'
        """, (granted_by_username,)).fetchone()
        if grantor is None:
            return "forbidden"

        target = conn.execute(
            "SELECT user_id FROM users WHERE username = %s", (username,)
        ).fetchone()
        if target is None:
            return "user_not_found"

        if target["user_id"] == grantor["user_id"]:
            return "already_super_admin"

        existing_role = conn.execute(
            "SELECT role FROM user_roles WHERE user_id = %s", (target["user_id"],)
        ).fetchone()
        if existing_role and existing_role["role"] == "super_admin":
            return "already_super_admin"

        conn.execute("""
            INSERT INTO user_roles (user_id, role, granted_by)
            VALUES (%s, 'contest_admin', %s)
            ON CONFLICT (user_id) DO UPDATE
            SET role = 'contest_admin', granted_by = EXCLUDED.granted_by,
                granted_at = NOW()
        """, (target["user_id"], grantor["user_id"]))
    return "added"


def remove_contest_admin(user_id, granted_by_username):
    with get_db() as conn:
        removed = conn.execute("""
            UPDATE user_roles r
            SET role = 'user', granted_by = NULL, granted_at = NOW()
            FROM users target, users actor, user_roles actor_role
            WHERE r.user_id = target.user_id
              AND target.user_id = %s
              AND target.user_id <> actor.user_id
              AND actor.username = %s
              AND actor_role.user_id = actor.user_id
              AND actor_role.role = 'super_admin'
              AND r.role = 'contest_admin'
            RETURNING r.user_id
        """, (user_id, granted_by_username)).fetchone()
        if removed is None:
            return None
        username = conn.execute(
            "SELECT username FROM users WHERE user_id = %s",
            (removed["user_id"],),
        ).fetchone()
    return username["username"] if username else None


def create_contest(title, description, starts_at, duration_minutes, creator, problem_ids):
    if not problem_ids or len(problem_ids) != len(set(problem_ids)):
        raise ValueError("Add at least one unique problem ID.")

    with get_db() as conn:
        admin = conn.execute("""
            SELECT u.user_id FROM users u
            JOIN user_roles r ON r.user_id = u.user_id
            WHERE u.username = %s AND r.role IN ('super_admin', 'contest_admin')
        """, (creator,)).fetchone()
        if admin is None:
            raise PermissionError("Only contest admins can create contests.")

        existing = conn.execute(
            "SELECT problem_id FROM problems WHERE problem_id = ANY(%s)",
            (problem_ids,),
        ).fetchall()
        found_ids = {row["problem_id"] for row in existing}
        missing_ids = [problem_id for problem_id in problem_ids if problem_id not in found_ids]
        if missing_ids:
            raise ValueError("Problem IDs not found: " + ", ".join(map(str, missing_ids)))

        contest = conn.execute("""
            INSERT INTO contests (title, description, starts_at, duration_minutes, created_by)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING contest_id
        """, (title, description, starts_at, duration_minutes, admin["user_id"])).fetchone()
        contest_id = contest["contest_id"]
        for position, problem_id in enumerate(problem_ids, start=1):
            conn.execute("""
                INSERT INTO contest_problems (contest_id, problem_id, points, position)
                VALUES (%s, %s, 100, %s)
            """, (contest_id, problem_id, position))
    return contest_id


def delete_contest(contest_id):
    """Delete a contest; related contest data is removed by foreign-key cascades."""
    with get_db() as conn:
        deleted = conn.execute(
            "DELETE FROM contests WHERE contest_id = %s RETURNING contest_id",
            (contest_id,),
        ).fetchone()
    return deleted is not None


def get_contests():
    with get_db() as conn:
        return conn.execute("""
            SELECT c.contest_id AS id, c.title, c.description, c.starts_at,
                   c.duration_minutes, c.created_at, u.username AS creator,
                   COUNT(DISTINCT cp.problem_id) AS problem_count,
                   COUNT(DISTINCT participants.user_id) AS participant_count,
                   CASE
                       WHEN NOW() < c.starts_at THEN 'Upcoming'
                       WHEN NOW() < c.starts_at + c.duration_minutes * INTERVAL '1 minute' THEN 'Live'
                       ELSE 'Ended'
                   END AS status
            FROM contests c
            JOIN users u ON u.user_id = c.created_by
            LEFT JOIN contest_problems cp ON cp.contest_id = c.contest_id
            LEFT JOIN contest_participants participants ON participants.contest_id = c.contest_id
            GROUP BY c.contest_id, u.username
            ORDER BY c.starts_at DESC
        """).fetchall()


def get_contest(contest_id):
    with get_db() as conn:
        return conn.execute("""
            SELECT c.contest_id AS id, c.title, c.description, c.starts_at,
                   c.duration_minutes, c.created_at, u.username AS creator,
                   c.starts_at + c.duration_minutes * INTERVAL '1 minute' AS ends_at,
                   CASE
                       WHEN NOW() < c.starts_at THEN 'Upcoming'
                       WHEN NOW() < c.starts_at + c.duration_minutes * INTERVAL '1 minute' THEN 'Live'
                       ELSE 'Ended'
                   END AS status
            FROM contests c JOIN users u ON u.user_id = c.created_by
            WHERE c.contest_id = %s
        """, (contest_id,)).fetchone()


def get_contest_problems(contest_id):
    with get_db() as conn:
        return conn.execute("""
            SELECT p.problem_id AS id, p.name, p.difficulty, p.visibility, p.creator,
                   cp.points, cp.position, p.time_limit_seconds
            FROM contest_problems cp
            JOIN problems p ON p.problem_id = cp.problem_id
            WHERE cp.contest_id = %s
            ORDER BY cp.position
        """, (contest_id,)).fetchall()


def is_contest_participant(contest_id, username):
    with get_db() as conn:
        row = conn.execute("""
            SELECT 1
            FROM contest_participants cp
            JOIN users u ON u.user_id = cp.user_id
            WHERE cp.contest_id = %s AND u.username = %s
        """, (contest_id, username)).fetchone()
    return row is not None


def join_contest(contest_id, username):
    with get_db() as conn:
        joined = conn.execute("""
            INSERT INTO contest_participants (contest_id, user_id)
            SELECT c.contest_id, u.user_id
            FROM contests c CROSS JOIN users u
            WHERE c.contest_id = %s AND u.username = %s
              AND NOW() < c.starts_at + c.duration_minutes * INTERVAL '1 minute'
            ON CONFLICT (contest_id, user_id) DO NOTHING
            RETURNING contest_id
        """, (contest_id, username)).fetchone()
    return joined is not None or is_contest_participant(contest_id, username)


def is_contest_problem(contest_id, problem_id):
    with get_db() as conn:
        row = conn.execute("""
            SELECT 1 FROM contest_problems
            WHERE contest_id = %s AND problem_id = %s
        """, (contest_id, problem_id)).fetchone()
    return row is not None


def save_contest_submission(
    contest_id, problem_id, username, language, code, verdict, runtime_seconds, submitted_at
):
    with get_db() as conn:
        return conn.execute("""
            INSERT INTO contest_submissions
                (contest_id, problem_id, user_id, language, code, verdict, runtime_seconds, submitted_at)
            SELECT %s, %s, user_id, %s, %s, %s, %s, %s
            FROM users WHERE username = %s
            RETURNING submission_id
        """, (
            contest_id, problem_id, language, code, verdict,
            runtime_seconds, submitted_at, username,
        )).fetchone()


def get_contest_standings(contest_id):
    with get_db() as conn:
        return conn.execute("""
            WITH first_accepted AS (
                SELECT DISTINCT ON (user_id, problem_id)
                       user_id, problem_id, submitted_at
                FROM contest_submissions
                WHERE contest_id = %s AND verdict = 'Accepted'
                ORDER BY user_id, problem_id, submitted_at
            )
            SELECT u.username,
                   COALESCE(SUM(CASE WHEN accepted.problem_id IS NULL THEN 0 ELSE cp.points END), 0) AS score,
                   COUNT(accepted.problem_id) AS solved,
                   COALESCE(SUM(CASE WHEN accepted.problem_id IS NULL THEN 0
                       ELSE EXTRACT(EPOCH FROM (accepted.submitted_at - c.starts_at)) END), 0)::BIGINT AS penalty_seconds
            FROM contest_participants participant
            JOIN users u ON u.user_id = participant.user_id
            JOIN contests c ON c.contest_id = participant.contest_id
            LEFT JOIN contest_problems cp ON cp.contest_id = participant.contest_id
            LEFT JOIN first_accepted accepted
                ON accepted.user_id = participant.user_id
               AND accepted.problem_id = cp.problem_id
            WHERE participant.contest_id = %s
            GROUP BY u.username
            ORDER BY score DESC, penalty_seconds ASC, u.username ASC
        """, (contest_id, contest_id)).fetchall()
