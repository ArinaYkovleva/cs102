import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.lab4.movies import load_histories, load_movies, recommented


class TestMovies(unittest.TestCase):
    def test_load_movies(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "movies.txt"
            path.write_text("3,Дюна\n2,Хатико\n", encoding="utf-8")
            catalog = load_movies(path)

        self.assertEqual(set(catalog), {2, 3})
        self.assertEqual(catalog[3].film_id, 3)
        self.assertEqual(catalog[3].name, "Дюна")

    def test_load_histories_keeps_repeat_views(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "histories.txt"
            path.write_text("2,1,3\n2,2,4\n", encoding="utf-8")
            histories = load_histories(path)

        self.assertEqual(histories, [[2, 1, 3], [2, 2, 4]])

    def test_counts_views_across_all_histories(self):
        histories = [[2, 1, 3], [2, 1], [3, 3, 3]]

        self.assertEqual(recommented([2, 4], histories), 3)

    def test_requires_at_least_half(self):
        histories = [[2, 1, 1, 1], [2, 4, 3]]

        self.assertEqual(recommented([2, 4, 5], histories), 3)

    def test_returns_none_when_all_candidates_are_watched(self):
        self.assertIsNone(recommented([2, 4], [[2], [4, 2]]))