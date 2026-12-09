import requests


class Movie:
    def __init__(self, omdb_json, detailed=False):
        self.title = omdb_json["Title"]
        self.year = omdb_json["Year"]
        self.imdb_id = omdb_json["imdbID"]
        self.type = "Movie"
        self.poster_url = omdb_json.get("Poster")
        if detailed:
            self.genres = omdb_json.get("Genre", "N/A")
            self.director = omdb_json.get("Director", "N/A")
            self.actors = omdb_json.get("Actors", "N/A")
            self.plot = omdb_json.get("Plot", "N/A")
            self.awards = omdb_json.get("Awards", "N/A")

    def __repr__(self):
        return self.title


class MovieClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.sess = requests.Session()

    def _request(self, **params):
        if not self.api_key:
            raise ValueError("Movie lookup requires an OMDB_API_KEY.")
        try:
            response = self.sess.get(
                "https://www.omdbapi.com/",
                params={"apikey": self.api_key, "r": "json", "type": "movie", **params},
                timeout=6,
            )
            data = response.json()
        except (requests.RequestException, ValueError):
            raise ValueError("Movie lookup is temporarily unavailable.") from None

        if data.get("Response") == "False":
            raise ValueError(data.get("Error", "Movie lookup failed."))
        if not response.ok:
            raise ValueError("Movie lookup is temporarily unavailable.")
        return data

    def search(self, search_string):
        movies, _ = self.search_page(search_string, page=1)
        return movies

    def search_page(self, search_string, page):
        data = self._request(s=search_string, page=page)
        movies = [Movie(item) for item in data["Search"]]
        return movies, page * 10 < int(data["totalResults"])

    def retrieve_movie_by_id(self, imdb_id):
        return Movie(self._request(i=imdb_id, plot="full"), detailed=True)
