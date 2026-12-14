from shortuuid import uuid


class Faker:
    @staticmethod
    def shortid():
        return uuid()

    def random_project_name():
        return f"New Project {Faker.shortid()}"

    def random_person_name():
        return f"John {Faker.shortid()}"
