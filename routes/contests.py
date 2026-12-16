from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import httpx
from flask import (
    Blueprint, abort, current_app, flash, redirect, render_template,
    request, session, url_for,
)

from database import (
    add_contest_admin, create_contest, delete_contest, get_contest, get_contest_problems,
    get_contest_standings, get_contests, get_problem, get_problems,
    get_user_role, is_contest_participant, is_contest_problem,
    join_contest, list_contest_admins, remove_contest_admin,
    set_problem_visibility,
    save_contest_submission,
)
from judge import judge
from markdown_translation import description_language
from markdown_utils import render_markdown

contests_bp = Blueprint("contests", __name__)
CAIRO = ZoneInfo("Africa/Cairo")


def _require_login():
    if "username" not in session:
        return redirect(url_for("login.log_in"))
    return None


def _require_contest_admin(super_admin_only=False):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect
    role = get_user_role(session["username"])
    allowed = {"super_admin"} if super_admin_only else {"super_admin", "contest_admin"}
    if role not in allowed:
        abort(403)
    return None


def _csrf_token():
    token = session.get("_csrf_token")
    if token is None:
        import secrets
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def _check_csrf():
    import hmac
    expected = session.get("_csrf_token", "")
    supplied = request.form.get("csrf_token", "")
    return bool(expected and hmac.compare_digest(expected, supplied))


@contests_bp.route("/contests")
def contest_list():
    username = session.get("username")
    contest_rows = get_contests()
    for contest in contest_rows:
        contest["starts_at_local"] = contest["starts_at"].astimezone(CAIRO).strftime("%b %d, %Y · %H:%M")
    return render_template(
        "contests.html",
        contests=contest_rows,
        username=username,
        role=get_user_role(username),
    )


@contests_bp.route("/contests/<int:contest_id>")
def contest_detail(contest_id):
    contest = get_contest(contest_id)
    if contest is None:
        abort(404)
    username = session.get("username")
    joined = bool(username and is_contest_participant(contest_id, username))
    problems = get_contest_problems(contest_id)
    standings = get_contest_standings(contest_id)
    starts_at_local = contest["starts_at"].astimezone(CAIRO).strftime("%b %d, %Y · %H:%M")
    ends_at_local = contest["ends_at"].astimezone(CAIRO).strftime("%b %d, %Y · %H:%M")
    return render_template(
        "contest_detail.html",
        contest=contest,
        starts_at_local=starts_at_local,
        ends_at_local=ends_at_local,
        problems=problems,
        standings=standings,
        username=username,
        role=get_user_role(username),
        joined=joined,
        csrf_token=_csrf_token() if username else "",
    )


@contests_bp.route("/contests/<int:contest_id>/join", methods=["POST"])
def join_contest_route(contest_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect
    if not _check_csrf():
        abort(400)
    if get_contest(contest_id) is None:
        abort(404)
    if not join_contest(contest_id, session["username"]):
        flash("This contest has ended, so registration is closed.", "error")
    else:
        flash("You are registered for this contest.", "success")
    return redirect(url_for("contests.contest_detail", contest_id=contest_id))


@contests_bp.route("/contests/<int:contest_id>/problems/<int:problem_id>")
def contest_problem(contest_id, problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect
    contest = get_contest(contest_id)
    if contest is None or not is_contest_problem(contest_id, problem_id):
        abort(404)
    if not is_contest_participant(contest_id, session["username"]):
        abort(403)
    if contest["status"] != "Live":
        flash("This problem can only be opened while the contest is live.", "error")
        return redirect(url_for("contests.contest_detail", contest_id=contest_id))
    problem = get_problem(problem_id)
    if problem is None:
        abort(404)
    return render_template(
        "problem.html",
        problem_id=problem["id"],
        problem_name=problem["name"],
        problem_difficulty=problem["difficulty"],
        time_limit_seconds=problem["time_limit_seconds"],
        problem_description_html=render_markdown(problem["description"]),
        description_source_language=description_language(problem["description"]),
        creator=problem["creator"],
        visibility=problem["visibility"],
        can_manage_visibility=(
            problem["creator"] == session["username"]
            or get_user_role(session["username"]) in {"super_admin", "contest_admin"}
        ),
        can_edit_problem=False,
        description_translation_url=url_for(
            "problem.translate_problem_description",
            problem_id=problem_id,
            contest_id=contest_id,
        ),
        username=session["username"],
        csrf_token=_csrf_token(),
        contest_id=contest_id,
        contest_title=contest["title"],
    )


@contests_bp.route(
    "/contests/<int:contest_id>/problems/<int:problem_id>/submit", methods=["POST"]
)
def contest_submit(contest_id, problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect
    contest = get_contest(contest_id)
    if contest is None or not is_contest_problem(contest_id, problem_id):
        abort(404)
    if not is_contest_participant(contest_id, session["username"]):
        abort(403)
    if contest["status"] != "Live":
        abort(403)
    if not _check_csrf():
        abort(400)

    problem = get_problem(problem_id)
    if problem is None:
        abort(404)
    language = request.form.get("language", "")
    code = request.form.get("code", "")
    submitted_at = datetime.now(timezone.utc)
    if not contest["starts_at"] <= submitted_at < contest["ends_at"]:
        abort(403)
    error_message = None
    try:
        result = judge.judge(
            language,
            code,
            problem["tests"],
            time_limit_seconds=problem["time_limit_seconds"],
        )
        run_time = sum(float(item.get("time") or 0) for item in result["tests"])
        save_contest_submission(
            contest_id, problem_id, session["username"], language, code,
            result["verdict"], run_time, submitted_at,
        )
    except ValueError as error:
        error_message = str(error)
    except judge.JudgeError:
        error_message = "Judge error"
    except httpx.HTTPError:
        current_app.logger.exception("Judge service failed for contest %s", contest_id)
        error_message = "Could not connect to the judge service"

    if error_message:
        return render_template(
            "submit.html", problem_name=problem["name"], verdict=error_message,
            passed=0, total=len(problem["tests"]),
        )
    return render_template(
        "submit.html",
        problem_name=f"{contest['title']} · {problem['name']}",
        verdict=result["verdict"],
        passed=result["passed"],
        total=result["total"],
        test_results=result["tests"],
    )


@contests_bp.route("/admin/contests/create", methods=["GET", "POST"])
def create_contest_route():
    denied = _require_contest_admin()
    if denied:
        return denied
    error = None
    form_data = {
        "title": "", "description": "", "starts_at": "",
        "duration_minutes": "60", "problem_ids": "",
    }
    if request.method == "POST":
        if not _check_csrf():
            abort(400)
        form_data = {
            "title": request.form.get("title", "").strip(),
            "description": request.form.get("description", "").strip(),
            "starts_at": request.form.get("starts_at", "").strip(),
            "duration_minutes": request.form.get("duration_minutes", "").strip(),
            "problem_ids": request.form.get("problem_ids", "").strip(),
        }
        try:
            start_local = datetime.fromisoformat(form_data["starts_at"])
            starts_at = start_local.replace(tzinfo=CAIRO).astimezone(timezone.utc)
            duration = int(form_data["duration_minutes"])
            id_tokens = form_data["problem_ids"].replace(",", " ").split()
            problem_ids = [int(token) for token in id_tokens]
            if not form_data["title"]:
                raise ValueError("Enter a contest title.")
            if not 1 <= duration <= 1440:
                raise ValueError("Duration must be between 1 minute and 24 hours.")
            if starts_at <= datetime.now(timezone.utc):
                raise ValueError("Choose a future start time.")
            contest_id = create_contest(
                form_data["title"], form_data["description"], starts_at,
                duration, session["username"], problem_ids,
            )
            flash("Contest created successfully.", "success")
            return redirect(url_for("contests.contest_detail", contest_id=contest_id))
        except (ValueError, OverflowError) as exc:
            error = str(exc) or "Enter valid contest details and problem IDs."
    return render_template(
        "contest_create.html",
        form_data=form_data,
        error=error,
        problems=get_problems(include_hidden=True),
        username=session["username"],
        csrf_token=_csrf_token(),
    )


@contests_bp.route(
    "/admin/contests/<int:contest_id>/problems/<int:problem_id>/publish",
    methods=["POST"],
)
def publish_contest_problem(contest_id, problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect
    if not _check_csrf():
        abort(400)

    contest = get_contest(contest_id)
    problem = get_problem(problem_id)
    if contest is None or problem is None or not is_contest_problem(contest_id, problem_id):
        abort(404)
    role = get_user_role(session["username"])
    if problem["creator"] != session["username"] and role not in {
        "super_admin", "contest_admin",
    }:
        abort(403)
    if contest["status"] != "Live":
        flash("A contest problem can only be published after the contest starts.", "error")
        return redirect(url_for("contests.contest_detail", contest_id=contest_id))

    result = set_problem_visibility(problem_id, "public", session["username"])
    if result == "contest_not_started":
        flash("This problem is also assigned to a contest that has not started.", "error")
    elif result != "updated":
        abort(404 if result == "not_found" else 403)
    else:
        flash("Problem is now public.", "success")
    return redirect(url_for("contests.contest_detail", contest_id=contest_id))


@contests_bp.route("/admin/contests/<int:contest_id>/delete", methods=["POST"])
def delete_contest_route(contest_id):
    denied = _require_contest_admin()
    if denied:
        return denied
    if not _check_csrf():
        abort(400)
    if not delete_contest(contest_id):
        abort(404)
    flash("Contest deleted successfully.", "success")
    return redirect(url_for("contests.contest_list"))


@contests_bp.route("/admin/users", methods=["GET", "POST"])
def admin_users():
    denied = _require_contest_admin(super_admin_only=True)
    if denied:
        return denied
    if request.method == "POST":
        if not _check_csrf():
            abort(400)
        result = add_contest_admin(
            request.form.get("username", "").strip(), session["username"]
        )
        messages = {
            "added": ("success", "Contest admin added."),
            "user_not_found": ("error", "No account has that username."),
            "already_super_admin": ("error", "That account already has the root role."),
            "forbidden": ("error", "Only TheArch can manage contest admins."),
        }
        category, message = messages[result]
        flash(message, category)
        return redirect(url_for("contests.admin_users"))
    return render_template(
        "admin_users.html",
        admins=list_contest_admins(),
        username=session["username"],
        csrf_token=_csrf_token(),
    )


@contests_bp.route("/admin/users/<int:user_id>/remove", methods=["POST"])
def remove_admin_route(user_id):
    denied = _require_contest_admin(super_admin_only=True)
    if denied:
        return denied
    if not _check_csrf():
        abort(400)
    removed = remove_contest_admin(user_id, session["username"])
    if removed:
        flash(f"{removed} is no longer a contest admin.", "success")
    else:
        flash("That contest admin could not be found.", "error")
    return redirect(url_for("contests.admin_users"))
