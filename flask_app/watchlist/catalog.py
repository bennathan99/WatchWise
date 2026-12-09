"""IMDb titles used for genre discovery alongside the existing OMDb title search."""

GENRES = (
    "Action", "Adventure", "Animation", "Biography", "Comedy", "Crime",
    "Documentary", "Drama", "Family", "Fantasy", "History", "Horror", "Music",
    "Musical", "Mystery", "Romance", "Sci-Fi", "Sport", "Thriller", "War", "Western",
)


def movie_genres(movie):
    return [genre for genre in movie.genres.split(", ") if genre != "N/A"]


# IMDb ID, title, year, and genres. Entries are ordered for the cold-start shortlist.
CATALOG = [
    ("tt1375666", "Inception", "2010", "Action, Adventure, Sci-Fi"),
    ("tt0114709", "Toy Story", "1995", "Animation, Adventure, Comedy"),
    ("tt0111161", "The Shawshank Redemption", "1994", "Drama"),
    ("tt0109830", "Forrest Gump", "1994", "Drama, Romance"),
    ("tt0816692", "Interstellar", "2014", "Adventure, Drama, Sci-Fi"),
    ("tt6751668", "Parasite", "2019", "Drama, Thriller"),
    ("tt0110912", "Pulp Fiction", "1994", "Crime, Drama"),
    ("tt0245429", "Spirited Away", "2001", "Animation, Adventure, Family, Fantasy"),
    ("tt0468569", "The Dark Knight", "2008", "Action, Crime, Drama"),
    ("tt0102926", "The Silence of the Lambs", "1991", "Crime, Drama, Thriller"),
    ("tt5052448", "Get Out", "2017", "Horror, Mystery, Thriller"),
    ("tt0081505", "The Shining", "1980", "Drama, Horror"),
    ("tt0088763", "Back to the Future", "1985", "Adventure, Comedy, Sci-Fi"),
    ("tt0118715", "The Big Lebowski", "1998", "Comedy, Crime"),
    ("tt2278388", "The Grand Budapest Hotel", "2014", "Adventure, Comedy, Crime"),
    ("tt2582802", "Whiplash", "2014", "Drama, Music"),
    ("tt3783958", "La La Land", "2016", "Comedy, Drama, Music, Musical, Romance"),
    ("tt0086976", "Amadeus", "1984", "Biography, Drama, Music"),
    ("tt0032138", "The Wizard of Oz", "1939", "Adventure, Family, Fantasy, Musical"),
    ("tt0097814", "Kiki's Delivery Service", "1989", "Animation, Family, Fantasy"),
    ("tt0120737", "The Lord of the Rings: The Fellowship of the Ring", "2001", "Adventure, Drama, Fantasy"),
    ("tt1853728", "Django Unchained", "2012", "Drama, Western"),
    ("tt0060196", "The Good, the Bad and the Ugly", "1966", "Adventure, Western"),
    ("tt0361748", "Inglourious Basterds", "2009", "Adventure, Drama, War"),
    ("tt0120815", "Saving Private Ryan", "1998", "Drama, War"),
    ("tt15398776", "Oppenheimer", "2023", "Biography, Drama, History"),
    ("tt1020072", "Selma", "2014", "Biography, Drama, History"),
    ("tt1210166", "Moneyball", "2011", "Biography, Drama, Sport"),
    ("tt0075148", "Rocky", "1976", "Drama, Sport"),
    ("tt7775622", "Free Solo", "2018", "Adventure, Documentary, Sport"),
    ("tt0388789", "Born into Brothels", "2004", "Documentary"),
    ("tt8946378", "Knives Out", "2019", "Comedy, Crime, Mystery"),
    ("tt1302006", "The Irishman", "2019", "Biography, Crime, Drama"),
    ("tt0107048", "Groundhog Day", "1993", "Comedy, Fantasy, Romance"),
    ("tt0088247", "The Terminator", "1984", "Action, Sci-Fi"),
]
