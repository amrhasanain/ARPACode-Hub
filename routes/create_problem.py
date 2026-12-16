from flask import Blueprint, redirect, render_template, request, session, url_for

from database import add_problem

create_problem_bp = Blueprint("create_problem", __name__)
ALLOWED_DIFFICULTIES = {"Easy", "Medium", "Hard"}
MAX_TEST_CASES = 40


@create_problem_bp.route("/create-problem", methods=["GET", "POST"])
def create_problem_route():
    if "username" not in session:
        return redirect(url_for("login.log_in"))

    error = None
    form_data = {
        "name": "",
        "difficulty": "",
        "description": "",
        "time_limit_seconds": "1.5",
        "visibility": "public",
    }
    test_cases = [{"input": "", "output": ""}]

    if request.method == "POST":
        form_data = {
            "name": request.form.get("name", "").strip(),
            "difficulty": request.form.get("difficulty", "").strip(),
            "description": request.form.get("description", "").strip(),
            "time_limit_seconds": request.form.get("time_limit_seconds", "1.5").strip(),
            "visibility": request.form.get("visibility", "public").strip(),
        }
        inputs = request.form.getlist("test_input[]")
        outputs = request.form.getlist("test_output[]")

        try:
            time_limit_seconds = float(form_data["time_limit_seconds"])
        except ValueError:
            time_limit_seconds = 0

        if not 0.1 <= time_limit_seconds <= 3:
            error = "Base time limit must be between 0.1 and 3 seconds."
        elif form_data["visibility"] not in {"public", "hidden"}:
            error = "Choose a valid problem visibility."
        elif len(inputs) != len(outputs):
            error = "Each test case needs both an input and an expected output."
        elif not form_data["name"] or not form_data["description"]:
            error = "Add a title and problem description before saving."
        elif form_data["difficulty"] not in ALLOWED_DIFFICULTIES:
            error = "Choose a valid difficulty."
        elif not inputs:
            error = "Add at least one test case."
        elif len(inputs) > MAX_TEST_CASES:
            error = f"You can add up to {MAX_TEST_CASES} test cases."
        else:
            test_cases = [
                {"input": test_input, "output": test_output}
                for test_input, test_output in zip(inputs, outputs)
            ]
            problem_id = add_problem(
                name=form_data["name"],
                difficulty=form_data["difficulty"],
                description=form_data["description"],
                creator=session["username"],
                tests=test_cases,
                time_limit_seconds=time_limit_seconds,
                visibility=form_data["visibility"],
            )
            return redirect(
                url_for("problem.problem_route", problem_id=problem_id)
            )

        if len(inputs) == len(outputs) and inputs:
            test_cases = [
                {"input": test_input, "output": test_output}
                for test_input, test_output in zip(inputs, outputs)
            ]
        else:
            test_cases = [{"input": "", "output": ""}]

    return render_template(
        "create_problem.html",
        error=error,
        form_data=form_data,
        test_cases=test_cases,
        username=session["username"],
    )
