from routes import first
from routes import login
from routes import signin
from routes import _404
from routes import home
from routes import problem
from routes import submit
from flask import Flask
from database import init_db

app = Flask(__name__)
app.secret_key = "my-key-123-key-key-123"
app.register_blueprint(signin.signin_bp)
app.register_blueprint(first.first_bp)
app.register_blueprint(login.login_bp)
app.register_blueprint(_404.notfound404)
app.register_blueprint(home.home)
app.register_blueprint(problem.problem)
app.register_blueprint(submit.submit)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
