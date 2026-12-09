from flask_login import UserMixin
from datetime import datetime, timezone

from bson import ObjectId
from . import db, login_manager



@login_manager.user_loader
def load_user(user_id):
    if ObjectId.is_valid(user_id):
        return User.objects(id=user_id).first()


class User(db.Document, UserMixin):
    username = db.StringField(
        required=True,
        unique=True,
        min_length=1,
        max_length=40
    )
    email = db.EmailField(
        required=True,
        unique=True
    )
    password = db.StringField(
        required=True
    )
    profile_pic = db.ImageField(
        required=False,
    )

    favorite_genres = db.ListField(db.StringField(), default=list)

    # A username change should not affect the identity stored in a login session.
    def get_id(self):
        return str(self.pk)

class Review(db.Document):
    commenter = db.ReferenceField(User, required=True)
    content = db.StringField(
        required=True,
        min_length=5,
        max_length=500
    )
    date = db.StringField(
        required=True
    )
    imdb_id = db.StringField(
        required=True,
        regex=r"^tt[0-9]{7,12}$"
    )
    movie_title = db.StringField(
        required=True,
        min_length=1,
        max_length=100
    )
    image = db.StringField()
    rating = db.IntField(min_value=1, max_value=5)
    genres = db.ListField(db.StringField(), default=list)


class WatchlistEntry(db.Document):
    owner = db.ReferenceField(User, required=True)
    imdb_id = db.StringField(required=True, regex=r"^tt[0-9]{7,12}$")
    title = db.StringField(required=True)
    year = db.StringField()
    poster_url = db.StringField()
    genres = db.ListField(db.StringField(), default=list)
    watched = db.BooleanField(default=False)
    added_at = db.DateTimeField(default=lambda: datetime.now(timezone.utc))

    meta = {"indexes": [{"fields": ["owner", "imdb_id"], "unique": True}]}
