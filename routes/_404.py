from flask import Blueprint, render_template

notfound404 = Blueprint("notfound404", __name__)

@notfound404.app_errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404