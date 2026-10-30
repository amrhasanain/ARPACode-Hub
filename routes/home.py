from flask import Blueprint, render_template, session, redirect, url_for
from database import get_problems
from markdown_utils import markdown_preview_text

home = Blueprint("home", __name__)

@home.route("/home")
def _home_():
    if "username" not in session:
        return redirect(url_for("login.log_in"))
    problems = get_problems()
    for problem in problems:
        problem["description_preview"] = markdown_preview_text(problem["description"])
    return render_template("home.html", problems=problems, username=session["username"])
