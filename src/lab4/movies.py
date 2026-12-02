from pathlib import Path


class Movies:
    def __init__(self, film_id, name):
        self.film_id = film_id
        self.name = name


class MovieCatalog:
    def __init__(self, path):
        self.movies = {}
        self.load_movies(path)

    def load_movies(self, path):
        f = open(path, 'r')
        for line in f:
            film_id, name = line.strip().split(',', 1)
            film_id = int(film_id)
            movie = Movies(film_id, name)
            self.movies[film_id] = movie
        f.close()


class RecommendationSystem:
    def __init__(self, path):
        self.histories = []
        self.load_histories(path)

    def load_histories(self, path):
        f = open(path, 'r')
        for i in f:
            parts = i.strip().split(',')
            history = [int(part) for part in parts]
            self.histories.append(history)
        f.close()

    def recommented(self, watched):
        similar_histories = []
        watched_set = set(watched)

        for history in self.histories:
            common = set(history) & watched_set
            if len(common) * 2 >= len(watched_set):
                similar_histories.append(history)

        candidates = set()
        for history in similar_histories:
            for film_id in history:
                if film_id not in watched_set:
                    candidates.add(film_id)

        counts = {}
        for history in self.histories:
            for film_id in history:
                if film_id in candidates:
                    counts[film_id] = counts.get(film_id, 0) + 1

        if not counts:
            return None
        return max(counts, key=counts.get)


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    catalog = MovieCatalog(folder / "movies.txt")
    system = RecommendationSystem(folder / "histories.txt")

    line = input()
    watched = [int(part) for part in line.split(",")]

    film_id = system.recommented(watched)

    if film_id is not None:
        print(catalog.movies[film_id].name)


