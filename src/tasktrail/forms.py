from datetime import date

from flask_wtf import FlaskForm
from wtforms import (
    DateField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms import PasswordField
from wtforms.validators import (
    DataRequired,
    InputRequired,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)
from wtforms.validators import (
    Email,
    EqualTo,
)

from .store import find_user_by_email


def strip_text(value):
    """Remove spaces from both ends of a text value."""
    return value.strip() if value else value


class ProjectForm(FlaskForm):
    name = StringField(
        "Name",
        filters=[strip_text],
        validators=[
            DataRequired(message="Please give your project a name."),
            Length(max=80, message="Keep the name to 80 characters or fewer."),
        ],
    )
    description = TextAreaField(
        "Description",
        filters=[strip_text],
        validators=[
            Length(max=500, message="Keep the description to 500 characters or fewer."),
        ],
    )
    submit = SubmitField("Create project")

class TaskForm(FlaskForm):
    title = StringField(
        "Title",
        filters=[strip_text],
        validators=[
            DataRequired(message="Please give the task a title."),
            Length(max=100, message="Keep the title to 100 characters or fewer."),
        ],
    )
    status = SelectField(
        "Status",
        choices=[
            ("todo", "To do"),
            ("in_progress", "In progress"),
            ("done", "Done"),
        ],
    )
    priority = IntegerField(
        "Priority (1 is the most important, 3 the least)",
        default=2,
        validators=[
            InputRequired(message="Please choose a priority."),
            NumberRange(min=1, max=3, message="Priority must be 1, 2 or 3."),
        ],
    )
    due = DateField(
        "Due date (optional)",
        validators=[Optional()],
    )
    submit = SubmitField("Save task")


class NewTaskForm(TaskForm):
    """The form for creating a task. It also rejects due dates in the past."""

    def validate_due(self, field):
        if field.data and field.data < date.today():
            raise ValidationError("The due date can't be in the past.")

def clean_email(value):
    """Remove spaces and use lower case, so 'Ada@Example.com ' matches 'ada@example.com'."""
    return value.strip().lower() if value else value


class RegistrationForm(FlaskForm):
    email = StringField(
        "Email",
        filters=[clean_email],
        validators=[
            DataRequired(message="Please enter your email address."),
            Email(message="That doesn't look like an email address."),
            Length(max=120, message="Keep your email to 120 characters or fewer."),
        ],
    )
    username = StringField(
        "Username",
        filters=[strip_text],
        validators=[
            DataRequired(message="Please choose a username."),
            Length(max=30, message="Keep your username to 30 characters or fewer."),
        ],
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Please choose a password."),
            Length(min=8, max=128, message="Use between 8 and 128 characters."),
        ],
    )
    confirm = PasswordField(
        "Confirm password",
        validators=[
            DataRequired(message="Please type your password again."),
            EqualTo("password", message="The two passwords don't match."),
        ],
    )
    submit = SubmitField("Create account")

    def validate_email(self, field):
        if find_user_by_email(field.data) is not None:
            raise ValidationError("An account with that email already exists.")


class LoginForm(FlaskForm):
    email = StringField(
        "Email",
        filters=[clean_email],
        validators=[DataRequired(message="Please enter your email address.")],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Please enter your password.")],
    )
    submit = SubmitField("Log in")