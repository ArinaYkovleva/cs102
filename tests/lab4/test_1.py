import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.lab4.movies import MovieCatalog, RecommendationSystem


class TestMovies(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def recommendation_system(self, data):
        path = self.folder / "histories.txt"
        path.write_text(data, encoding="utf-8")
        return RecommendationSystem(path)

    def test_load_movies(self):
        path = self.folder / "movies.txt"
        path.write_text("3,Дюна\n2,Хатико\n", encoding="utf-8")
        catalog = MovieCatalog(path).movies

        self.assertEqual(set(catalog), {2, 3})
        self.assertEqual(catalog[3].film_id, 3)
        self.assertEqual(catalog[3].name, "Дюна")

    def test_load_histories_keeps_repeat_views(self):
        system = self.recommendation_system("2,1,3\n2,2,4\n")

        self.assertEqual(system.histories, [[2, 1, 3], [2, 2, 4]])

    def test_counts_views_across_all_histories(self):
        system = self.recommendation_system("2,1,3\n2,1\n3,3,3\n")

        self.assertEqual(system.recommented([2, 4]), 3)

    def test_requires_at_least_half(self):
        system = self.recommendation_system("2,1,1,1\n2,4,3\n")

        self.assertEqual(system.recommented([2, 4, 5]), 3)

    def test_returns_none_when_all_candidates_are_watched(self):
        system = self.recommendation_system("2\n4,2\n")

        self.assertIsNone(system.recommented([2, 4]))
