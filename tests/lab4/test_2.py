import unittest
from src.lab4.respondents import Respondent, Survey, AgeGroup


class TestRespondents(unittest.TestCase):

    def test_respondent(self):
        respondent = Respondent("Иванов Иван", 20)
        self.assertEqual(respondent.name, "Иванов Иван")
        self.assertEqual(respondent.age, 20)

    def test_find_group(self):
        survey = Survey([18, 25, 35])
        self.assertEqual(survey.find_group(20), 25)

    def test_boundary(self):
        survey = Survey([18, 25, 35])
        self.assertEqual(survey.find_group(18), 18)
        self.assertEqual(survey.find_group(19), 25)

    def test_last_group(self):
        survey = Survey([18, 25, 35])
        self.assertIsNone(survey.find_group(105))

    def test_create_groups(self):
        survey = Survey([18, 25, 35])
        survey.create_groups()
        self.assertEqual(len(survey.groups), 4)

    def test_distribute_respondents(self):
        survey = Survey([18, 25, 35])
        respondent = Respondent("Иванов Иван", 20)

        survey.respondents.append(respondent)
        survey.create_groups()
        survey.distribute_respondents()

        self.assertEqual(
            survey.groups[1].respondents, [respondent]
        )

    def test_sort_age(self):
        group = AgeGroup(19, 25)
        group.respondents = [
            Respondent("Иванов Иван", 20),
            Respondent("Петров Петр", 24)
        ]

        group.sort_respondents()
        self.assertEqual(group.respondents[0].age, 24)

    def test_sort_name(self):
        group = AgeGroup(19, 25)
        group.respondents = [
            Respondent("Петров Петр", 20),
            Respondent("Иванов Иван", 20)
        ]

        group.sort_respondents()
        self.assertEqual(
            group.respondents[0].name, "Иванов Иван"
        )


if __name__ == "__main__":
    unittest.main()