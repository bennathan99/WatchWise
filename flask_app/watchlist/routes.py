from collections import Counter

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from mongoengine import NotUniqueError

from .. import movie_client
from ..forms import PreferenceForm, ViewingStatusForm, WatchlistForm
from ..models import Review, WatchlistEntry
from .catalog import CATALOG, GENRES, movie_genres

watchlist = Blueprint("watchlist", __name__)


def personal_entries():
    return WatchlistEntry.objects(owner=current_user.id).order_by("-added_at")


def suggestions(entries, reviews):
    entries_by_id = {entry.imdb_id: entry for entry in entries}
    catalog_genres = {imdb_id: genres.split(", ") for imdb_id, _, _, genres in CATALOG}
    weights = Counter({genre: 3 for genre in current_user.favorite_genres})
    ratings = {}
    for review in reviews:
        if review.rating is not None:
            ratings[review.imdb_id] = review
    for review in ratings.values():
        saved = entries_by_id.get(review.imdb_id)
        genres = review.genres or (saved.genres if saved else catalog_genres.get(review.imdb_id, []))
        for genre in genres:
            weights[genre] += review.rating - 3

    excluded = set(entries_by_id) | {review.imdb_id for review in reviews}
    candidates = []
    for imdb_id, title, year, genre_text in CATALOG:
        if imdb_id in excluded:
            continue
        genres = genre_text.split(", ")
        matches = [genre for genre in genres if weights[genre] > 0]
        score = sum(weights[genre] for genre in genres)
        candidates.append(dict(imdb_id=imdb_id, title=title, year=year, matches=matches, score=score))
    return sorted(candidates, key=lambda movie: movie["score"], reverse=True)


@watchlist.get("/watchlist")
@login_required
def saved_movies():
    return render_template(
        "watchlist.html", entries=personal_entries(), action_form=WatchlistForm(),
        status_form=ViewingStatusForm(),
    )


@watchlist.post("/watchlist/add/<movie_id>")
@login_required
def add(movie_id):
    if not WatchlistForm().validate_on_submit():
        abort(400)
    if personal_entries().filter(imdb_id=movie_id).first() is None:
        try:
            movie = movie_client.retrieve_movie_by_id(movie_id)
        except ValueError as error:
            flash(str(error))
            return redirect(url_for("movies.movie_detail", movie_id=movie_id))
        if movie.imdb_id != movie_id:
            abort(404)
        try:
            WatchlistEntry(
                owner=current_user.id, imdb_id=movie_id, title=movie.title, year=movie.year,
                poster_url=movie.poster_url, genres=movie_genres(movie),
            ).save()
        except NotUniqueError:
            # A concurrent request already added this movie.
            pass
    return redirect(url_for("watchlist.saved_movies"))


@watchlist.post("/watchlist/status/<movie_id>")
@login_required
def update_status(movie_id):
    form = ViewingStatusForm()
    if not form.validate_on_submit():
        abort(400)
    if not personal_entries().filter(imdb_id=movie_id).update_one(set__watched=form.status.data == "watched"):
        abort(404)
    return redirect(url_for("watchlist.saved_movies"))


@watchlist.post("/watchlist/remove/<movie_id>")
@login_required
def remove(movie_id):
    if not WatchlistForm().validate_on_submit():
        abort(400)
    if not personal_entries().filter(imdb_id=movie_id).delete():
        abort(404)
    return redirect(url_for("watchlist.saved_movies"))


@watchlist.route("/recommendations", methods=["GET", "POST"])
@login_required
def recommendations():
    form = PreferenceForm()
    form.genres.choices = [(genre, genre) for genre in GENRES]
    if form.validate_on_submit():
        current_user.update(set__favorite_genres=form.genres.data)
        return redirect(url_for("watchlist.recommendations"))
    if request.method == "GET":
        form.genres.data = current_user.favorite_genres

    reviews = list(Review.objects(commenter=current_user.id).order_by("id"))
    return render_template(
        "recommendations.html", form=form,
        movies=suggestions(list(personal_entries()), reviews)[:12],
    )


def viewing_charts(entries, ratings):
    import plotly.graph_objects as go

    watched = [entry for entry in entries if entry.watched]
    genres = Counter(genre for entry in watched for genre in entry.genres)
    counts = Counter(review.rating for review in ratings)
    breakdowns = [
        ("Viewing status", ["To watch", "Watched"], [len(entries) - len(watched), len(watched)]),
        ("Watched movies by genre", list(genres), list(genres.values())),
        ("Rating distribution", [str(value) for value in range(1, 6)],
         [counts[value] for value in range(1, 6)]),
    ]
    charts = []
    for title, labels, values in breakdowns:
        if not any(values):
            charts.append((title, None))
            continue
        figure = go.Figure(go.Bar(
            x=labels, y=values, marker_color="#a78bfa",
            hovertemplate="%{x}: %{y}<extra></extra>",
        ))
        figure.update_layout(
            template="plotly_dark", height=290, margin=dict(l=40, r=15, t=15, b=45),
            paper_bgcolor="#181824", plot_bgcolor="#181824",
            yaxis=dict(dtick=1, rangemode="tozero"), xaxis=dict(type="category", automargin=True),
        )
        charts.append((title, figure.to_html(
            full_html=False, include_plotlyjs="cdn" if not any(html for _, html in charts) else False,
            config={"responsive": True, "displaylogo": False},
        )))
    return charts


@watchlist.get("/dashboard")
@login_required
def dashboard():
    entries = list(personal_entries())
    reviews = list(Review.objects(commenter=current_user.id).order_by("id"))
    ratings = [review for review in reversed(reviews) if review.rating is not None]
    return render_template(
        "dashboard.html", entries=entries, ratings=ratings,
        watched=sum(entry.watched for entry in entries),
        recommendations=suggestions(entries, reviews)[:4],
        charts=viewing_charts(entries, ratings),
    )
