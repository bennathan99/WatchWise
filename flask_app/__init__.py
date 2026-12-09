import os

from flask import Flask, render_template
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_mongoengine import MongoEngine
from pymongo.errors import ConfigurationError, ServerSelectionTimeoutError

from .client import MovieClient

db = MongoEngine()
login_manager = LoginManager()
bcrypt = Bcrypt()
movie_client = MovieClient(os.getenv("OMDB_API_KEY", ""))

from .users.routes import users
from .movies.routes import movies
from .watchlist.routes import watchlist


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_pyfile("config.py")
    if test_config is not None:
        app.config.update(test_config)
    movie_client.api_key = app.config.get("OMDB_API_KEY", os.getenv("OMDB_API_KEY", ""))

    try:
        db.init_app(app)
    except ConfigurationError:
        raise RuntimeError(
            "MongoDB configuration failed. Check MONGODB_HOST and, for Atlas, "
            "verify the cluster is active and copy its current driver URI."
        ) from None

    login_manager.init_app(app)
    login_manager.login_view = "users.login"
    bcrypt.init_app(app)

    app.register_blueprint(users)
    app.register_blueprint(movies)
    app.register_blueprint(watchlist)
    app.register_error_handler(404, lambda error: (render_template("404.html"), 404))
    app.register_error_handler(
        ServerSelectionTimeoutError,
        lambda error: (render_template("database_unavailable.html"), 503),
    )
    return app
