from flask import Blueprint, render_template, request, session, redirect, url_for
from database import get_db
from argon2 import PasswordHasher
from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError,
)

login_bp = Blueprint("login", __name__)
password_hasher = PasswordHasher()  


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

            try:
                user = db.execute(
                    """
                    SELECT username, password_hash
                    FROM users
                    WHERE email = %s AND username = %s
                    """,
                    (email, username)
                ).fetchone()
            finally:
                db.close()

            if user is None:
                error = "Invalid username, password or email"
            else:
                try:
                    password_hasher.verify(user["password_hash"], password)
                    session["username"] = user["username"]
                    return redirect(url_for("home._home_"))
                except (
                    VerifyMismatchError,
                    VerificationError,
                    InvalidHashError,
                ):
                    error = "Invalid username, password or email"

    return render_template("login.html", error=error)