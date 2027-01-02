from datetime import datetime
from liceo.people.domain import entities, vo, commands


def _add_nationality_command() -> commands.AddNationalityCommand:
    return commands.AddNationalityCommand(
        added_by=vo.UserId("user"),
        id=vo.NationalityId("nationality-id"),
        country_code="es",
        country_name="spain",
        type="BIRTH",
        notes="notes",
        use_birth_date=True,
        start_at=None,
        ends_at=datetime.now(),
    )


def test_add_nationality_successfully(person: entities.Person):
    command = _add_nationality_command()
    person.add_nationality(command)

    assert len(person.nationalities) == 1
    assert len(person._events) == 3
    assert person.nationalities.first.id == command.id
    assert person.nationalities.first.country_code == command.country_code
    assert person.nationalities.first.country_name == command.country_name
    assert person.nationalities.first.start_at
    assert person.nationalities.first.type == command.type
    assert person.nationalities.first.notes


def test_update_nationality_successfully(person: entities.Person):
    add_command = _add_nationality_command()
    person.add_nationality(add_command)

    saved_nationality = person.nationalities.first

    assert saved_nationality.country_code == "es"
    assert saved_nationality.country_name == "spain"
    assert saved_nationality.type == "BIRTH"

    person.update_nationality(
        commands.UpdateNationalityCommand(
            updated_by=vo.UserId("user"),
            id=add_command.id,
            country_code="fr",
            country_name="france",
            type="PARENTHOOD",
            notes=None,
            use_birth_date=False,
            start_at=datetime(year=1987, month=1, day=10),
            ends_at=datetime(year=2007, month=3, day=3),
        )
    )

    assert saved_nationality.country_code == "fr"
    assert saved_nationality.country_name == "france"
    assert saved_nationality.type == "PARENTHOOD"
    assert saved_nationality.start_at == datetime(year=1987, month=1, day=10)
    assert saved_nationality.ends_at == datetime(year=2007, month=3, day=3)

    # checking events
    assert len(person.nationalities) == 1
    assert len(person._events) == 4
    assert len(person._events) == person._version


def test_delete_nationality_successfully(person: entities.Person):
    person.add_nationality(_add_nationality_command())

    assert len(person.nationalities) == 1

    person.delete_nationality(
        commands.DeleteNationalityCommand(
            person.nationalities.first.id, deleted_by=vo.UserId("superuser")
        )
    )

    assert len(person.nationalities) == 0
    assert len(person._events) == person._version
