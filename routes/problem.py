import hmac
import secrets

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from database import delete_problem, get_problem

problem = Blueprint("problem", __name__)


def _require_login():
    if "username" not in session:
        return redirect(url_for("login.log_in"))
    return None


@problem.route("/problems/<int:problem_id>")
def problem_route(problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect

    problem_data = get_problem(problem_id)
    if problem_data is None:
        abort(404)

    csrf_token = session.get("_csrf_token")
    if csrf_token is None:
        csrf_token = secrets.token_urlsafe(32)
        session["_csrf_token"] = csrf_token

    return render_template(
        "problem.html",
        problem_id=problem_data["id"],
        problem_name=problem_data["name"],
        problem_difficulty=problem_data["difficulty"],
        problem_description=problem_data["description"],
        creator=problem_data["creator"],
        username=session["username"],
        csrf_token=csrf_token,
    )


@problem.route("/problems/<int:problem_id>/delete", methods=["POST"])
def delete_problem_route(problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect

    expected_token = session.get("_csrf_token", "")
    submitted_token = request.form.get("csrf_token", "")
    if not expected_token or not hmac.compare_digest(expected_token, submitted_token):
        abort(400)

    was_deleted = delete_problem(problem_id, session["username"])
    if not was_deleted:
        # Hide whether the problem exists when the requester is not its creator.
        abort(404)

    session.pop("_csrf_token", None)
    flash("Problem deleted successfully.", "success")
    return redirect(url_for("home._home_"))
