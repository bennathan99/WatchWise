# WatchWise

WatchWise extends Project 4’s Flask movie search and review app with a private watchlist, genre preferences, recommendations, and an interactive viewing dashboard.

## Setup

Use Python 3.9 or later. From the project directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Create a local `.env` file with your own values:

```dotenv
SECRET_KEY=replace-with-a-random-secret
OMDB_API_KEY=replace-with-your-omdb-key
MONGODB_HOST=mongodb://127.0.0.1:27017/movie_reviews
```

Generate the Flask secret with `python -c 'import secrets; print(secrets.token_hex(32))'`. Start MongoDB locally, or use the driver connection string from your active MongoDB Atlas cluster. To keep your Project 4 accounts and reviews, use the same database name and deployment as before. Keep `.env` private.

Run `flask run` and open `http://127.0.0.1:5000`.

If PyMongo reports that a DNS query name does not exist, verify the cluster is active, then copy the current URI from **Atlas → Connect → Drivers**. For a `mongodb+srv://` URI, you can check DNS with `dig SRV _mongodb._tcp.<cluster-hostname>`. If Atlas offers a standard driver URI for your cluster, use the complete Atlas-generated URI.

## Features

- **Movies** (`/`, `/search-results`, `/movies/<movie_id>`) searches OMDb by title and displays movie details and public reviews. Signed-in users can post, edit, and delete their own reviews, with an optional 1–5 rating.
- **Users** (`/register`, `/login`, `/account`) handles registration, login, and profile updates. MongoDB stores usernames, emails, bcrypt password hashes, favorite genres, and profile images.
- **Watchlist** (`/watchlist`, `/watchlist/add/<movie_id>`, `/recommendations`, `/dashboard`) saves movies and viewing statuses per account. Recommendations rank a curated catalog using favorite genres and the latest rating each user has given a movie. Saved and reviewed movies are excluded.
- The dashboard shows saved titles, ratings, recommendations, and interactive Plotly charts for viewing status, watched genres, and rating distribution. The charts load Plotly.js from its CDN.

Existing Project 4 reviews appear without a star rating until their authors add one. Existing accounts can sign back in after the session identity change.

## Deploy to Vercel

Import the Git repository into Vercel with the Flask framework preset. Use the directory containing `app.py` as the project root. Vercel imports the Flask app from that file and uses Python 3.12.

In the Vercel project settings, set `OMDB_API_KEY`, `MONGODB_HOST`, and `SECRET_KEY` for Production. Use a fresh Flask secret and the driver URI for an active MongoDB Atlas cluster. Configure the Atlas IP access list to permit the deployment's outbound traffic. Keep local `.env` files out of the repository and deployment.

After deploying, open the production URL in a private browser window. Register, search for a movie, add it to your watchlist, and mark it watched. Check that the dashboard shows the new viewing activity.
