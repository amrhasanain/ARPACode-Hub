import httpx
from flask import Blueprint, current_app, render_template, session, redirect, url_for, abort, request
from database import get_problem, get_user_role
from judge import judge

submit = Blueprint("submit", __name__)

@submit.route("/problems/<int:problem_id>/submit", methods=["POST"])
def _submit_(problem_id):
    if "username" not in session:
        return redirect(url_for("login.log_in"))

    problem_data = get_problem(problem_id)
    if problem_data is None:
        abort(404)
    if (
        problem_data["visibility"] == "hidden"
        and problem_data["creator"] != session["username"]
        and get_user_role(session["username"]) not in {"super_admin", "contest_admin"}
    ):
        abort(404)

    language = request.form.get("language", "")
    code = request.form.get("code", "")
    tests = problem_data["tests"]

    try:
        result = judge.judge(
            language,
            code,
            tests,
            time_limit_seconds=problem_data["time_limit_seconds"],
        )
    except ValueError as error:
        return render_template(
            "submit.html",
            problem_name=problem_data["name"],
            verdict=str(error),
            passed=0,
            total=len(tests),
        )
    except judge.JudgeError as error:
        error_message = str(error)
    except httpx.HTTPError as error:
        current_app.logger.exception(
            "Judge service request failed while judging problem %s", problem_id
        )
        error_message = judge.service_error_message(error)

    if "error_message" in locals():
        return render_template(
            "submit.html",
            problem_name=problem_data["name"],
            verdict=error_message,
            passed=0,
            total=len(tests),
        )

    return render_template(
        "submit.html",
        problem_name=problem_data["name"],
        verdict=result["verdict"],
        passed=result["passed"],
        total=result["total"],
        test_results=result["tests"],
    )
