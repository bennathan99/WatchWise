import os
import secrets

from dotenv import load_dotenv

load_dotenv()
SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
MONGODB_HOST = os.environ.get("MONGODB_HOST", "mongodb://127.0.0.1:27017/movie_reviews")
