import hmac
import secrets

from flask import Blueprint, abort, current_app, flash, jsonify, redirect, render_template, request, session, url_for

from database import (
    delete_problem, get_contest, get_problem, get_user_role,
    is_contest_participant, is_contest_problem, is_problem_in_live_contest,
    set_problem_visibility,
)
from markdown_utils import render_markdown
from markdown_translation import TranslationError, description_language, translate_markdown

problem = Blueprint("problem", __name__)


def _require_login():
    if "username" not in session:
        return redirect(url_for("login.log_in"))
    return None


def _can_view_problem(problem_data, username, contest_id=None):
    if problem_data["visibility"] == "public" or problem_data["creator"] == username:
        return True
    if get_user_role(username) in {"super_admin", "contest_admin"}:
        return True
    if contest_id is None:
        return False
    contest = get_contest(contest_id)
    return bool(
        contest
        and contest["status"] == "Live"
        and is_contest_problem(contest_id, problem_data["id"])
        and is_contest_participant(contest_id, username)
    )


@problem.route("/problems/<int:problem_id>")
def problem_route(problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect

    problem_data = get_problem(problem_id)
    if problem_data is None:
        abort(404)
    if not _can_view_problem(problem_data, session["username"]):
        abort(404)

    csrf_token = session.get("_csrf_token")
    if csrf_token is None:
        csrf_token = secrets.token_urlsafe(32)
        session["_csrf_token"] = csrf_token

    role = get_user_role(session["username"])
    can_manage_problem = (
        problem_data["creator"] == session["username"]
        or role in {"super_admin", "contest_admin"}
    )
    contest_is_live = is_problem_in_live_contest(problem_id)

    return render_template(
        "problem.html",
        problem_id=problem_data["id"],
        problem_name=problem_data["name"],
        problem_difficulty=problem_data["difficulty"],
        time_limit_seconds=problem_data["time_limit_seconds"],
        problem_description_html=render_markdown(problem_data["description"]),
        description_source_language=description_language(problem_data["description"]),
        creator=problem_data["creator"],
        visibility=problem_data["visibility"],
        username=session["username"],
        can_manage_visibility=can_manage_problem,
        can_edit_problem=can_manage_problem and not contest_is_live,
        description_translation_url=url_for(
            "problem.translate_problem_description", problem_id=problem_id
        ),
        csrf_token=csrf_token,
    )


@problem.route("/problems/<int:problem_id>/description-translation")
def translate_problem_description(problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect

    target = request.args.get("language", "")
    if target not in {"ar", "en"}:
        abort(400)

    problem_data = get_problem(problem_id)
    if problem_data is None:
        abort(404)
    contest_id_value = request.args.get("contest_id")
    try:
        contest_id = int(contest_id_value) if contest_id_value else None
    except ValueError:
        abort(400)
    if not _can_view_problem(problem_data, session["username"], contest_id):
        abort(404)

    try:
        translated = translate_markdown(problem_data["description"], target)
    except TranslationError:
        current_app.logger.exception("Markdown translation failed for problem %s", problem_id)
        return jsonify(error="Translation service is temporarily unavailable."), 503

    return jsonify(description_html=str(render_markdown(translated)))


@problem.route("/problems/<int:problem_id>/visibility", methods=["POST"])
def change_problem_visibility(problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect

    expected_token = session.get("_csrf_token", "")
    submitted_token = request.form.get("csrf_token", "")
    if not expected_token or not hmac.compare_digest(expected_token, submitted_token):
        abort(400)

    visibility = request.form.get("visibility", "")
    result = set_problem_visibility(problem_id, visibility, session["username"])
    if result == "not_found":
        abort(404)
    if result == "forbidden":
        abort(403)
    if result == "contest_not_started":
        flash("This problem is attached to a future contest and cannot be published yet.", "error")
    elif result != "updated":
        abort(400)
    else:
        flash(
            "Problem is now public." if visibility == "public" else "Problem is now hidden.",
            "success",
        )
    return redirect(url_for("problem.problem_route", problem_id=problem_id))


@problem.route("/problems/<int:problem_id>/delete", methods=["POST"])
def delete_problem_route(problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect

    expected_token = session.get("_csrf_token", "")
    submitted_token = request.form.get("csrf_token", "")
    if not expected_token or not hmac.compare_digest(expected_token, submitted_token):
        abort(400)

    delete_result = delete_problem(problem_id, session["username"])
    if delete_result == "not_found":
        # Hide whether the problem exists when the requester is not its creator.
        abort(404)
    if delete_result == "in_use":
        flash(
            "This problem is attached to a contest. A contest admin must delete that contest before the problem can be deleted.",
            "error",
        )
        return redirect(url_for("problem.problem_route", problem_id=problem_id))

    session.pop("_csrf_token", None)
    flash("Problem deleted successfully.", "success")
    return redirect(url_for("home._home_"))
