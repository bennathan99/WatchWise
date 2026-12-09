from flask_login import current_user
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import (
    PasswordField, SelectField, SelectMultipleField, StringField, SubmitField,
    TextAreaField, widgets,
)
from wtforms.validators import (
    InputRequired,
    Optional,
    Length,
    Email,
    EqualTo,
    ValidationError,
)


from .models import User


class SearchForm(FlaskForm):
    search_query = StringField(
        "Query", validators=[InputRequired(), Length(min=1, max=100)]
    )
    submit = SubmitField("Search")


class MovieReviewForm(FlaskForm):
    text = TextAreaField(
        "Review", filters=[lambda text: text.strip() if text else text],
        validators=[InputRequired(), Length(min=5, max=500)]
    )
    rating = SelectField(
        "Your rating",
        choices=[("", "Choose a rating")] + [(str(value), f"{value} / 5") for value in range(1, 6)],
        validators=[Optional()],
    )
    submit = SubmitField("Post review")


class RegistrationForm(FlaskForm):
    username = StringField(
        "Username", validators=[InputRequired(), Length(min=1, max=40)]
    )
    email = StringField("Email", validators=[InputRequired(), Email()])
    password = PasswordField("Password", validators=[InputRequired()])
    confirm_password = PasswordField(
        "Confirm Password", validators=[InputRequired(), EqualTo("password")]
    )
    submit = SubmitField("Sign Up")

    def validate_username(self, username):
        user = User.objects(username=username.data).first()
        if user is not None:
            raise ValidationError("Username is taken")

    def validate_email(self, email):
        user = User.objects(email=email.data).first()
        if user is not None:
            raise ValidationError("Email is taken")


class LoginForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[InputRequired()]
    )
    password = PasswordField(
        "Password",
        validators=[InputRequired()]
    )
    submit = SubmitField("Log In")


class UpdateUsernameForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[InputRequired(), Length(min=1, max=40)])
    
    submit_username = SubmitField("Update Username")

    def validate_username(self, username):
        user = User.objects(username=username.data).first()
        if user is not None and user.username != current_user.username:
            raise ValidationError("Username is taken")


class UpdateProfilePicForm(FlaskForm):
    picture = FileField(
    "Profile Picture",
    validators=[FileRequired(), FileAllowed(["jpg", "png"])]
    )   
    submit_picture = SubmitField("Submit Picture")


class WatchlistForm(FlaskForm):
    submit = SubmitField("Add to watchlist")


class ViewingStatusForm(FlaskForm):
    status = SelectField(
        "Viewing status", choices=[("planned", "To watch"), ("watched", "Watched")],
        validators=[InputRequired()],
    )


class PreferenceForm(FlaskForm):
    genres = SelectMultipleField(
        "Favorite genres",
        option_widget=widgets.CheckboxInput(),
        widget=widgets.ListWidget(prefix_label=False),
    )
    submit = SubmitField("Save preferences")
