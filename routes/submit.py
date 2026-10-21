import httpx
from flask import Blueprint, render_template, session, redirect, url_for, abort, request
from problems.fetcher import get_problem
from judge import judge

submit = Blueprint("submit", __name__)

@submit.route("/problems/<int:problem_id>/submit", methods=["POST"])
def _submit_(problem_id):
    if "username" not in session:
        return redirect(url_for("login.log_in"))

    problem_data = get_problem(problem_id)
    if problem_data is None:
        abort(404)

    language = request.form.get("language", "")
    code = request.form.get("code", "")
    tests = problem_data["tests"]

    try:
        result = judge.judge(language, code, tests)
    except ValueError as error:
        return render_template(
            "submit.html",
            problem_name=problem_data["name"],
            verdict=str(error),
            passed=0,
            total=len(tests),
        )
    except judge.JudgeError:
        error_message = "Judge error"
    except httpx.HTTPError:
        error_message = "Could not connect to Wandbox"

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
    )