import base64

from flask import Blueprint, abort, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from mongoengine.errors import ValidationError

from .. import login_manager, movie_client
from ..forms import MovieReviewForm, SearchForm, WatchlistForm
from ..models import Review, User, WatchlistEntry
from ..utils import current_time
from ..watchlist.catalog import movie_genres

movies = Blueprint("movies", __name__)


def get_b64_img(username):
    user = User.objects(username=username).first()
    if user and user.profile_pic:
        return base64.b64encode(user.profile_pic.read()).decode("utf-8")


@movies.route("/", methods=["GET", "POST"])
def index():
    form = SearchForm()
    if form.validate_on_submit():
        return redirect(url_for("movies.query_results", q=form.search_query.data))
    return render_template("index.html", form=form)


@movies.get("/search-results")
@movies.get("/search-results/<path:query>")
def query_results(query=None):
    query = (query or request.args.get("q", "")).strip()
    if not query or len(query) > 100:
        return render_template("query.html", error_msg="Enter a movie title up to 100 characters.")
    page = max(1, request.args.get("page", 1, type=int))
    try:
        results, has_next = movie_client.search_page(query, page)
    except ValueError as error:
        return render_template("query.html", error_msg=str(error), query=query, page=page)
    return render_template(
        "query.html", results=results, query=query, page=page, has_next=has_next,
    )


def apply_review_form(review, form):
    review.content = form.text.data
    review.rating = int(form.rating.data) if form.rating.data else None


@movies.route("/movies/<movie_id>", methods=["GET", "POST"])
def movie_detail(movie_id):
    if request.method == "POST" and not current_user.is_authenticated:
        return login_manager.unauthorized()
    try:
        result = movie_client.retrieve_movie_by_id(movie_id)
    except ValueError as error:
        return render_template("movie_detail.html", error_msg=str(error))
    if result.imdb_id != movie_id:
        abort(404)

    form = MovieReviewForm()
    if form.validate_on_submit():
        review = Review(
            commenter=current_user.id, date=current_time(), imdb_id=movie_id,
            movie_title=result.title, genres=movie_genres(result),
        )
        apply_review_form(review, form)
        review.save()
        return redirect(request.path)

    saved = current_user.is_authenticated and WatchlistEntry.objects(
        owner=current_user.id, imdb_id=movie_id,
    ).first()
    reviews = list(Review.objects(imdb_id=movie_id).order_by("-id").select_related())
    avatars = {}
    for review in reviews:
        author = review.commenter
        if author and author.profile_pic and author.id not in avatars:
            avatars[author.id] = base64.b64encode(author.profile_pic.read()).decode("utf-8")
    return render_template(
        "movie_detail.html", form=form, movie=result, reviews=reviews, avatars=avatars,
        saved=saved, action_form=WatchlistForm(),
    )


def own_review(review_id):
    try:
        review = Review.objects(id=review_id, commenter=current_user.id).first()
    except ValidationError:
        abort(404)
    if review is None:
        abort(404)
    return review


@movies.route("/reviews/<review_id>/edit", methods=["GET", "POST"])
@login_required
def edit_review(review_id):
    review = own_review(review_id)
    form = MovieReviewForm(text=review.content, rating=str(review.rating or ""))
    if form.validate_on_submit():
        apply_review_form(review, form)
        review.save()
        return redirect(url_for("movies.movie_detail", movie_id=review.imdb_id))
    return render_template("edit_review.html", form=form, review=review)


@movies.post("/reviews/<review_id>/delete")
@login_required
def delete_review(review_id):
    if not WatchlistForm().validate_on_submit():
        abort(400)
    review = own_review(review_id)
    review.delete()
    return redirect(url_for("movies.movie_detail", movie_id=review.imdb_id))


@movies.get("/user/<username>")
def user_detail(username):
    user = User.objects(username=username).first()
    if user is None:
        return render_template("user_detail.html", error="User not found", image=None)
    return render_template(
        "user_detail.html", user=user, reviews=Review.objects(commenter=user),
        image=get_b64_img(username) if user.profile_pic else None,
    )
