from routes import first
from routes import login
from routes import signup
from routes import _404
from routes import home
from routes import problem
from routes import submit
from routes import create_problem
from flask import Flask
from database import init_db

app = Flask(__name__)
app.secret_key = "my-key-123-key-key-123"
app.register_blueprint(signup.signup_bp)
app.register_blueprint(first.first_bp)
app.register_blueprint(login.login_bp)
app.register_blueprint(_404.notfound404)
app.register_blueprint(home.home)
app.register_blueprint(problem.problem)
app.register_blueprint(submit.submit)
app.register_blueprint(create_problem.create_problem_bp)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)

