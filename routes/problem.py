from flask import Blueprint, render_template, session, redirect, url_for, abort
from problems.fetcher import get_problem

problem = Blueprint("problem", __name__)

@problem.route("/problems/<int:problem_id>")
def problem_route(problem_id):
    if "username" not in session:
        return redirect(url_for("login.log_in"))
    if (get_problem(problem_id) != None):
        __problem__ = get_problem(problem_id)
        return render_template("problem.html",problem_name=__problem__["name"],problem_difficulty=__problem__["difficulty"],problem_description=__problem__["description"])
    else:
        abort(404)
    