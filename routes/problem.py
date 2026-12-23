import hmac
import secrets

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, session, url_for
from flask import current_app

from database import (
    delete_problem, get_contest, get_problem, get_user_role,
    is_contest_participant, is_contest_problem, is_problem_in_live_contest,
    set_problem_visibility,
)
from markdown_utils import render_markdown
from translation_provider import (
    TranslationProviderError, decrypt_api_key, encrypt_api_key,
    normalize_provider_endpoint, translate_markdown_with_provider,
)

problem = Blueprint("problem", __name__)
TRANSLATION_SESSION_KEY = "problem_translation_provider"


def _require_login():
    if "username" not in session:
        return redirect(url_for("login.log_in"))
    return None


def _can_view_problem(problem_data, username, contest_id=None):
    if problem_data["visibility"] == "public" or problem_data["creator"] == username:
        return True
    if get_user_role(username) in {"super_admin", "contest_admin"}:
        return True
    if contest_id is None:
        return False
    contest = get_contest(contest_id)
    return bool(
        contest
        and contest["status"] == "Live"
        and is_contest_problem(contest_id, problem_data["id"])
        and is_contest_participant(contest_id, username)
    )


def translation_ui_context(problem_id, contest_id=None):
    settings = session.get(TRANSLATION_SESSION_KEY, {})
    values = {"problem_id": problem_id}
    if contest_id is not None:
        values["contest_id"] = contest_id
    return {
        "translation_settings_saved": bool(settings.get("api_key_encrypted")),
        "translation_provider_url": settings.get("provider_url", ""),
        "translation_model": settings.get("model", ""),
        "translation_settings_action": url_for("problem.save_translation_settings", **values),
        "translation_action": url_for("problem.translate_problem_description", **values),
    }


def _translation_request_problem(problem_id):
    problem_data = get_problem(problem_id)
    if problem_data is None:
        abort(404)
    contest_id_value = request.args.get("contest_id", "").strip()
    try:
        contest_id = int(contest_id_value) if contest_id_value else None
    except ValueError:
        abort(400)

    username = session["username"]
    if contest_id is None:
        if not _can_view_problem(problem_data, username):
            abort(404)
    else:
        contest = get_contest(contest_id)
        if (
            contest is None
            or contest["status"] != "Live"
            or not is_contest_problem(contest_id, problem_id)
            or not is_contest_participant(contest_id, username)
        ):
            abort(404)
    return problem_data


def _valid_translation_csrf():
    expected = session.get("_csrf_token", "")
    supplied = request.form.get("csrf_token", "")
    return bool(expected and hmac.compare_digest(expected, supplied))


@problem.route("/problems/<int:problem_id>")
def problem_route(problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect

    problem_data = get_problem(problem_id)
    if problem_data is None:
        abort(404)
    if not _can_view_problem(problem_data, session["username"]):
        abort(404)

    csrf_token = session.get("_csrf_token")
    if csrf_token is None:
        csrf_token = secrets.token_urlsafe(32)
        session["_csrf_token"] = csrf_token

    role = get_user_role(session["username"])
    can_manage_problem = (
        problem_data["creator"] == session["username"]
        or role in {"super_admin", "contest_admin"}
    )
    contest_is_live = is_problem_in_live_contest(problem_id)

    return render_template(
        "problem.html",
        problem_id=problem_data["id"],
        problem_name=problem_data["name"],
        problem_difficulty=problem_data["difficulty"],
        time_limit_seconds=problem_data["time_limit_seconds"],
        problem_description_html=render_markdown(problem_data["description"]),
        creator=problem_data["creator"],
        visibility=problem_data["visibility"],
        username=session["username"],
        can_manage_visibility=can_manage_problem,
        can_edit_problem=can_manage_problem and not contest_is_live,
        **translation_ui_context(problem_id),
        csrf_token=csrf_token,
    )


@problem.route("/problems/<int:problem_id>/translation-settings", methods=["POST"])
def save_translation_settings(problem_id):
    if "username" not in session:
        return jsonify(error="Please log in first."), 401
    if not _valid_translation_csrf():
        return jsonify(error="Please refresh the page and try again."), 400
    _translation_request_problem(problem_id)
    provider_url = request.form.get("provider_url", "").strip()
    model = request.form.get("model", "").strip()
    api_key = request.form.get("api_key", "").strip()
    previous = session.get(TRANSLATION_SESSION_KEY, {})
    if not model or len(model) > 120 or len(api_key) > 512:
        return jsonify(error="Enter a model and a valid API key."), 400
    if not api_key and not previous.get("api_key_encrypted"):
        return jsonify(error="Enter an API key."), 400
    try:
        endpoint = normalize_provider_endpoint(provider_url)
        if not api_key and endpoint != previous.get("provider_url"):
            return jsonify(error="Enter an API key for the new provider URL."), 400
        encrypted_key = (
            encrypt_api_key(api_key, current_app.secret_key)
            if api_key else previous["api_key_encrypted"]
        )
    except TranslationProviderError as error:
        return jsonify(error=str(error)), 400
    session[TRANSLATION_SESSION_KEY] = {
        "provider_url": endpoint, "model": model, "api_key_encrypted": encrypted_key,
    }
    return jsonify(saved=True, provider_url=endpoint, model=model)


@problem.route("/problems/<int:problem_id>/description-translation", methods=["POST"])
def translate_problem_description(problem_id):
    if "username" not in session:
        return jsonify(error="Please log in first."), 401
    if not _valid_translation_csrf():
        return jsonify(error="Please refresh the page and try again."), 400
    problem_data = _translation_request_problem(problem_id)
    settings = session.get(TRANSLATION_SESSION_KEY, {})
    if not settings.get("api_key_encrypted"):
        return jsonify(error="Save your provider settings first."), 400
    try:
        api_key = decrypt_api_key(settings["api_key_encrypted"], current_app.secret_key)
        translated = translate_markdown_with_provider(
            problem_data["description"], settings["provider_url"], settings["model"], api_key,
        )
    except TranslationProviderError as error:
        return jsonify(error=str(error)), 502
    return jsonify(description_html=str(render_markdown(translated)))


@problem.route("/problems/<int:problem_id>/visibility", methods=["POST"])
def change_problem_visibility(problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect

    expected_token = session.get("_csrf_token", "")
    submitted_token = request.form.get("csrf_token", "")
    if not expected_token or not hmac.compare_digest(expected_token, submitted_token):
        abort(400)

    visibility = request.form.get("visibility", "")
    result = set_problem_visibility(problem_id, visibility, session["username"])
    if result == "not_found":
        abort(404)
    if result == "forbidden":
        abort(403)
    if result == "contest_not_started":
        flash("This problem is attached to a future contest and cannot be published yet.", "error")
    elif result != "updated":
        abort(400)
    else:
        flash(
            "Problem is now public." if visibility == "public" else "Problem is now hidden.",
            "success",
        )
    return redirect(url_for("problem.problem_route", problem_id=problem_id))


@problem.route("/problems/<int:problem_id>/delete", methods=["POST"])
def delete_problem_route(problem_id):
    login_redirect = _require_login()
    if login_redirect:
        return login_redirect

    expected_token = session.get("_csrf_token", "")
    submitted_token = request.form.get("csrf_token", "")
    if not expected_token or not hmac.compare_digest(expected_token, submitted_token):
        abort(400)

    delete_result = delete_problem(problem_id, session["username"])
    if delete_result == "not_found":
        # Hide whether the problem exists when the requester is not its creator.
        abort(404)
    if delete_result == "in_use":
        flash(
            "This problem is attached to a contest. A contest admin must delete that contest before the problem can be deleted.",
            "error",
        )
        return redirect(url_for("problem.problem_route", problem_id=problem_id))

    session.pop("_csrf_token", None)
    flash("Problem deleted successfully.", "success")
    return redirect(url_for("home._home_"))
