from flask import (  Flask  ,  abort  ,  render_template  ,  request  ,  session  ,  redirect  ,  url_for )
from flask_compress import Compress
from flask_mail import (  Mail  ,  Message)
import bcrypt
from m2h import (  Markdown2HTML  ,  MinifyHTML)
from database import (  get_db  ,  init_db  )


#############################
""" Routing System """
app = Flask(__name__)
mail = Mail(app)
app.config["SERVER_NAME"] = "supzed.local:5000"
app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USERNAME"] = "supzed.app@gmail.com"
app.config["MAIL_PASSWORD"] = "lupw vchc kyyu lokr"
app.config["MAIL_USE_TLS"] = False
app.config["MAIL_USE_SSL"] = True
app.secret_key = "mysecretkey-b8b-b"

Compress(app)
mail.init_app(app)
""" HomePage """
@app.route("/")
def home():
    return render_template("homepage.html")


""" signup """
@app.route("/create-account",methods=["GET","POST"])
def createAccount():
    if request.method == "POST":
        username = request.form["username"].strip().lower()
        password = request.form["password"]
        db = get_db()
        existing = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if existing:
            db.close()
            return render_template("createaccpage.html", error="This username is already used")
        password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
        db.execute(
            "INSERT INTO users (username, password_hash) VALUES (? , ?)",
            (username,password_hash.decode("utf-8"))
        )
        db.commit()
        db.close()
        session["username"] = username
        return redirect(url_for("editor"))
    return render_template("createaccpage.html")

""" Log in """

@app.route("/login",methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip().lower()
        password = request.form["password"]
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if user is None:
            db.close()
            return render_template("loginpage.html", error="Invalid username or password")
        
        stored_hash = user["password_hash"]
        if bcrypt.checkpw(password.encode("utf-8"),stored_hash.encode("utf-8")):
            session["username"] = username
            return redirect(url_for("editor"))
        db.close()
        return render_template("loginpage.html", error="Invalid username or password")
    return render_template("loginpage.html")


@app.route("/editor", methods=["GET", "POST"])
def editor():
    if "username" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        db = get_db()
        data = request.get_json()
        markdown_text = data["markdown"]
        html = Markdown2HTML(markdown_text).execute()
        html = session["html"] = html
        print(html)
        return html

    return render_template("editor.html")


@app.route("/publish", methods=["GET", "POST"])
def publish():
    if "username" not in session:
        return redirect(url_for("login"))

    if "html" not in session:
        return redirect(url_for("editor"))

    if request.method == "POST":
        # استخدام .get() يمنع BadRequestKeyError عند غياب الحقل
        name = request.form.get("name", "").strip()

        if not name:
            return render_template("publish.html", error="Please enter the Slug/Name")

        db = get_db()
        try:
            existing = db.execute(
                "SELECT user_id FROM users WHERE name = ? AND username != ?",
                (name, session["username"])
            ).fetchone()

            if existing:
                return render_template("publish.html", error="This name is already used")

            db.execute(
                """
                UPDATE users
                SET name = ? 
                WHERE username = ?
                """,
                (name, session["username"])
            )
            with open(f"static/{session["username"]}.html","w",encoding="utf-8") as file:
                file.write(MinifyHTML().Minify(session["html"]))

            db.commit()
            session["name"] = name
            
            return redirect(
                url_for(
                    "user_portfolio",
                    username=session["username"],
                    name=name
                )
            )
        finally:
            # ضمان إغلاق الاتصال بالـ DB في جميع الأحوال
            db.close()

    return render_template("publish.html")

@app.route("/<name>")
def user_portfolio(name):
    db = get_db()

    user = db.execute(
        "SELECT * FROM users WHERE name = ?",
        (name,)
    ).fetchone()

    print("REQUEST USERNAME:", name)
    print("DATABASE USER:", dict(user) if user else None)

    db.close()

    if user is None:
        abort(404)

    try:
        with open(f"static/{user['username']}.html", "r", encoding="utf-8") as file:
            html = file.read()
    except FileNotFoundError:
        abort(404)
    return render_template("protifolio.html",title=name,html=html)


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1",port=5000,debug=True)