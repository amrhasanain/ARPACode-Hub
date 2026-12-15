from flask import Blueprint, render_template, request, session, redirect, url_for
from database import get_db
from argon2 import PasswordHasher
from psycopg.errors import UniqueViolation

signup_bp = Blueprint("signup", __name__)
password_hasher = PasswordHasher()  # Argon2id افتراضيًا


@signup_bp.route("/signup", methods=["GET", "POST"])
def sign_up():
    error = None

    if request.method == "POST":
        email = request.form.get("email")
        username = request.form.get("username")
        password = request.form.get("password")

        if username and username.casefold() == "thearch".casefold():
            error = "This username is reserved."
        elif not email or not username or not password:
            error = "Please fill in all fields"
        else:
            db = get_db()

            try:
                existing_user = db.execute(
                    """
                    SELECT email, username
                    FROM users
                    WHERE email = %s OR username = %s
                    """,
                    (email, username)
                ).fetchone()

                if existing_user:
                    if existing_user["email"] == email:
                        error = "This email is already used"
                    else:
                        error = "This username is already used"
                else:
                    password_hash = password_hasher.hash(password)

                    db.execute(
                        """
                        INSERT INTO users (email, username, password_hash)
                        VALUES (%s, %s, %s)
                        """,
                        (email, username, password_hash)
                    )
                    db.execute("""
                        INSERT INTO user_roles (user_id, role)
                        SELECT user_id, 'user' FROM users WHERE username = %s
                        ON CONFLICT (user_id) DO NOTHING
                    """, (username,))
                    db.commit()

                    session["username"] = username
                    return redirect(url_for("home._home_"))

            except UniqueViolation:
                # احتياطًا لو طلبان سجّلا نفس البريد أو الاسم في نفس الوقت
                db.rollback()
                error = "This email or username is already used"
            finally:
                db.close()

    return render_template("signup.html", error=error)
