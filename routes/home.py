from flask import Blueprint, render_template, session
from database import get_problems
from markdown_utils import markdown_preview_text

home = Blueprint("home", __name__)

@home.route("/")
@home.route("/home")
def _home_():
    problems = get_problems()
    for problem in problems:
        problem["description_preview"] = markdown_preview_text(problem["description"])
    return render_template(
        "home.html",
        problems=problems,
        username=session.get("username"),
    )
