from flask import Blueprint, render_template, session
from database import get_problems
from database import get_user_role
from markdown_utils import markdown_preview_text

home = Blueprint("home", __name__)

@home.route("/")
@home.route("/home")
def _home_():
    username = session.get("username")
    problems = get_problems(username=username)
    for problem in problems:
        problem["description_preview"] = markdown_preview_text(problem["description"])
    return render_template(
        "home.html",
        problems=problems,
        username=username,
        role=get_user_role(username),
    )
