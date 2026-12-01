import sys


class Respondent:
    def __init__(self, name, age):
        self.name = name
        self.age = age


class Survey:
    def __init__(self, boundaries):
        self.boundaries = boundaries
        self.respondents = []
        self.groups = []

    def read_respondents(self):
        while True:
            line = input()
            if line == "END":
                break
            else:
                name, age = line.strip().split(',', 1)
                respondent = Respondent(name, int(age))
                self.respondents.append(respondent)

    def find_group(self, age):
        for upper in self.boundaries:
            if age <= upper:
                return upper
        return None

    def create_groups(self):
        lower = 0
        for upper in self.boundaries:
            group = AgeGroup(lower, upper)
            self.groups.append(group)
            lower = upper + 1
        group = AgeGroup(lower, None)
        self.groups.append(group)

    def distribute_respondents(self):
        for respondent in self.respondents:
            upper = self.find_group(respondent.age)
            for group in self.groups:
                if group.upper == upper:
                    group.respondents.append(respondent)
                    break

    def sort_groups(self):
        for group in self.groups:
            group.sort_respondents()

    def print_results(self):
        for group in reversed(self.groups):
            group.print_group()


class AgeGroup:
    def __init__(self, lower, upper):
        self.lower = lower
        self.upper = upper
        self.respondents = []

    def sort_respondents(self):
        self.respondents.sort(key=lambda r: (-r.age, r.name))

    def print_group(self):
        if not self.respondents:
            return

        if self.upper is None:
            label = f"{self.lower}+"
        else:
            label = f"{self.lower}-{self.upper}"

        people = []
        for respondent in self.respondents:
            people.append(f"{respondent.name} ({respondent.age})")

        print(label + ": " + ", ".join(people))


if __name__ == "__main__":
    boundaries = [int(i) for i in sys.argv[1:]]

    survey = Survey(boundaries)
    survey.read_respondents()
    survey.create_groups()
    survey.distribute_respondents()
    survey.sort_groups()
    survey.print_results()



