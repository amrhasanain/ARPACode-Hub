from flask import Blueprint, render_template, request, session, redirect, url_for
from database import get_db
import bcrypt

login_bp = Blueprint("login", __name__)

@login_bp.route("/login", methods=["GET", "POST"])
def log_in():
    error = None
    if request.method == "POST":
        email = request.form.get("email")
        username = request.form.get("username")
        password = request.form.get("password")

        if not email or not username or not password:
            error = "Please fill in all fields"
        else:
            db = get_db()

            user = db.execute(
                """
                SELECT * FROM users
                WHERE email = ? AND username = ?
                """,
                (email, username)
            ).fetchone()

            db.close()

            if user is None:
                error = "Invalid username, password or email"
            else:
                stored_hash = user["password_hash"]

                if bcrypt.checkpw(
                    password.encode("utf-8"),
                    stored_hash.encode("utf-8")
                ):
                    session["username"] = user["username"]
                    return redirect(url_for("home._home_"))
                else:
                    error = "Invalid username, password or email"

    return render_template("login.html", error=error)
