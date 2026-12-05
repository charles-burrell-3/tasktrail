from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from ..forms import LoginForm, RegistrationForm
from ..security import safe_next_url
from ..store import add_user, find_user_by_email

bp = Blueprint("auth", __name__)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("projects.index"))

    form = RegistrationForm()

    if form.validate_on_submit():
        user = add_user(form.email.data, form.username.data, form.password.data)
        login_user(user)
        flash(f"Welcome to TaskTrail, {user.username}!", "success")
        return redirect(url_for("projects.index"))

    return render_template("register.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("projects.index"))

    form = LoginForm()

    if form.validate_on_submit():
        user = find_user_by_email(form.email.data)
        if user is not None and user.check_password(form.password.data):
            login_user(user)
            flash(f"Welcome back, {user.username}!", "success")
            next_url = safe_next_url(request.args.get("next"))
            return redirect(next_url or url_for("projects.index"))
        flash("Incorrect email or password.", "danger")

    return render_template("login.html", form=form)


@bp.route("/logout", methods=["POST"])
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.home"))
