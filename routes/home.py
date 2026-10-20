from flask import Blueprint, render_template, session, redirect, url_for
from problems.problemsloader import readproblems

home = Blueprint("home", __name__)

@home.route("/home")
def _home_():
    if "username" not in session:
        return redirect(url_for("login.log_in"))
    return render_template("home.html",problems=readproblems(),username=session["username"])