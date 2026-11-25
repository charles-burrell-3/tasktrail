from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField


class ProjectForm(FlaskForm):
    name = StringField("Name")
    description = TextAreaField("Description")
    submit = SubmitField("Create project")