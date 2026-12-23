import hmac
import secrets

from flask import (
    Blueprint, abort, flash, redirect, render_template, request, session, url_for,
)

from database import (
    add_problem, get_problem, get_user_role, is_problem_in_live_contest,
    update_problem,
)

create_problem_bp = Blueprint("create_problem", __name__)
ALLOWED_DIFFICULTIES = {"Easy", "Medium", "Hard"}
MAX_TEST_CASES = 100


@create_problem_bp.route("/learn-more/json_format", methods=["GET"])
def json_format_help_route():
    return render_template("json_format_help.html", username=session.get("username"))


def _require_login():
    if "username" not in session:
        return redirect(url_for("login.log_in"))
    return None


def _csrf_token():
    token = session.get("_csrf_token")
    if token is None:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def _check_csrf():
    expected = session.get("_csrf_token", "")
    supplied = request.form.get("csrf_token", "")
    return bool(expected and hmac.compare_digest(expected, supplied))


def _form_data_from_request():
    return {
        "name": request.form.get("name", "").strip(),
        "difficulty": request.form.get("difficulty", "").strip(),
        "description": request.form.get("description", "").strip(),
        "time_limit_seconds": request.form.get("time_limit_seconds", "1.5").strip(),
        "visibility": request.form.get("visibility", "public").strip(),
    }


def _validate_problem_form(form_data, inputs, outputs):
    try:
        time_limit_seconds = float(form_data["time_limit_seconds"])
    except ValueError:
        time_limit_seconds = 0

    if not 0.1 <= time_limit_seconds <= 3:
        return "Base time limit must be between 0.1 and 3 seconds.", 0
    if form_data["visibility"] not in {"public", "hidden"}:
        return "Choose a valid problem visibility.", time_limit_seconds
    if len(inputs) != len(outputs):
        return "Each test case needs both an input and an expected output.", time_limit_seconds
    if not form_data["name"] or not form_data["description"]:
        return "Add a title and problem description before saving.", time_limit_seconds
    if form_data["difficulty"] not in ALLOWED_DIFFICULTIES:
        return "Choose a valid difficulty.", time_limit_seconds
    if not inputs:
        return "Add at least one test case.", time_limit_seconds
    if len(inputs) > MAX_TEST_CASES:
        return f"You can add up to {MAX_TEST_CASES} test cases.", time_limit_seconds
    return None, time_limit_seconds


def _test_cases(inputs, outputs):
    if len(inputs) != len(outputs) or not inputs:
        return [{"input": "", "output": ""}]
    return [
        {"input": test_input, "output": test_output}
        for test_input, test_output in zip(inputs, outputs)
    ]


def _render_form(*, error, form_data, test_cases, username, editing, problem_id=None):
    return render_template(
        "create_problem.html",
        error=error,
        form_data=form_data,
        test_cases=test_cases,
        username=username,
        editing=editing,
        problem_id=problem_id,
        form_action=(
            url_for("create_problem.edit_problem_route", problem_id=problem_id)
            if editing else url_for("create_problem.create_problem_route")
        ),
        csrf_token=_csrf_token(),
    )


@create_problem_bp.route("/create-problem", methods=["GET", "POST"])
def create_problem_route():
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect

    form_data = {
        "name": "", "difficulty": "", "description": "",
        "time_limit_seconds": "1.5", "visibility": "public",
    }
    test_cases = [{"input": "", "output": ""}]
    error = None

    if request.method == "POST":
        if not _check_csrf():
            abort(400)
        form_data = _form_data_from_request()
        inputs = request.form.getlist("test_input[]")
        outputs = request.form.getlist("test_output[]")
        error, time_limit_seconds = _validate_problem_form(form_data, inputs, outputs)
        test_cases = _test_cases(inputs, outputs)
        if error is None:
            problem_id = add_problem(
                name=form_data["name"],
                difficulty=form_data["difficulty"],
                description=form_data["description"],
                creator=session["username"],
                tests=test_cases,
                time_limit_seconds=time_limit_seconds,
                visibility=form_data["visibility"],
            )
            return redirect(url_for("problem.problem_route", problem_id=problem_id))

    return _render_form(
        error=error,
        form_data=form_data,
        test_cases=test_cases,
        username=session["username"],
        editing=False,
    )


@create_problem_bp.route("/problems/<int:problem_id>/edit", methods=["GET", "POST"])
def edit_problem_route(problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect

    problem = get_problem(problem_id)
    if problem is None:
        abort(404)
    username = session["username"]
    role = get_user_role(username)
    if problem["creator"] != username and role not in {"super_admin", "contest_admin"}:
        abort(404)
    if is_problem_in_live_contest(problem_id):
        flash("A problem cannot be edited while its contest is live.", "error")
        return redirect(url_for("problem.problem_route", problem_id=problem_id))

    form_data = {
        "name": problem["name"],
        "difficulty": problem["difficulty"],
        "description": problem["description"],
        "time_limit_seconds": str(problem["time_limit_seconds"]),
        "visibility": problem["visibility"],
    }
    test_cases = problem["tests"] or [{"input": "", "output": ""}]
    error = None

    if request.method == "POST":
        if not _check_csrf():
            abort(400)
        form_data = _form_data_from_request()
        inputs = request.form.getlist("test_input[]")
        outputs = request.form.getlist("test_output[]")
        error, time_limit_seconds = _validate_problem_form(form_data, inputs, outputs)
        test_cases = _test_cases(inputs, outputs)
        if error is None:
            result = update_problem(
                problem_id=problem_id,
                name=form_data["name"],
                difficulty=form_data["difficulty"],
                description=form_data["description"],
                actor=username,
                tests=test_cases,
                time_limit_seconds=time_limit_seconds,
                visibility=form_data["visibility"],
            )
            if result == "updated":
                flash("Problem updated successfully.", "success")
                return redirect(url_for("problem.problem_route", problem_id=problem_id))
            if result == "not_found":
                abort(404)
            if result == "forbidden":
                abort(403)
            if result == "contest_live":
                flash("A problem cannot be edited while its contest is live.", "error")
                return redirect(url_for("problem.problem_route", problem_id=problem_id))
            if result == "contest_not_started":
                error = "Keep this problem hidden until its contest starts."
            else:
                error = "Choose a valid problem visibility."

    return _render_form(
        error=error,
        form_data=form_data,
        test_cases=test_cases,
        username=username,
        editing=True,
        problem_id=problem_id,
    )
