from flask import Blueprint, render_template, request, session, redirect, url_for
from database import get_db
import bcrypt


signin_bp = Blueprint("signin", __name__)

@signin_bp.route("/signin", methods=["GET", "POST"])
def sign_in():
    error = None
    if request.method == "POST":
        email = request.form.get("email")
        username = request.form.get("username")
        password = request.form.get("password")

        if not email or not username or not password:
            error = "Please fill in all fields"
        else:
            db = get_db()
            existing_email = db.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()
            if existing_email:
                db.close()
                error = "This email is already used"
            else:
                existing_username = db.execute(
                    "SELECT * FROM users WHERE username = ?",
                    (username,)
                ).fetchone()
                if existing_username:
                    db.close()
                    error = "This username is already used"
                else:
                    password_hash = bcrypt.hashpw(
                        password.encode("utf-8"),
                        bcrypt.gensalt()
                    )
                    db.execute(
                        """
                        INSERT INTO users (email, username, password_hash)
                        VALUES (?, ?, ?)
                        """,
                        (email, username, password_hash.decode("utf-8"))
                    )
                    db.commit()
                    db.close()
                    session["username"] = username
                    return redirect(url_for("home._home_"))
    return render_template("signin.html", error=error)