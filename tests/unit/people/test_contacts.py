from datetime import datetime

import pytest

from liceo.people.domain import entities, vo, commands, errors


def test_add_emergency_contact_successfully(person: entities.Person):
    initial_emergency_contact_id = person.emergency_contact.id.id

    person.add_contact(
        commands.AddContactCommand(
            id=vo.ContactId("contact-id-2"),
            name="another-contact",
            type=vo.ContactType.SOCIAL,
            relationship=vo.ContactRelationship.FRIEND,
            value="@friend",
            notes="notes",
            is_emergency=True,
            added_by=vo.UserId("admin"),
        )
    )

    assert len(person.contacts) == 2
    assert person._version == 4
    assert person.emergency_contact.id.id != initial_emergency_contact_id
    assert person.emergency_contact.id.id == "contact-id-2"


def test_delete_contact_successfully(person: entities.Person):
    initial_emergency_contact_id = person.emergency_contact.id.id

    person.add_contact(
        commands.AddContactCommand(
            id=vo.ContactId("contact-id-2"),
            name="another-contact",
            type=vo.ContactType.SOCIAL,
            relationship=vo.ContactRelationship.FRIEND,
            value="@friend",
            notes="notes",
            is_emergency=False,
            added_by=vo.UserId("admin"),
        )
    )

    assert len(person.contacts) == 2
    assert person._version == 3
    assert person.emergency_contact.id.id == initial_emergency_contact_id


def test_delete_contact_fails_because_only_one_contact(person: entities.Person):
    with pytest.raises(errors.ThereMustBeAtLeastOneContact):
        person.delete_contact(
            commands.DeleteContactCommand(
                contact_id=person.emergency_contact.id,
                deleted_by=vo.UserId(id="user-id"),
            )
        )


def test_delete_contact_fails_because_trying_to_delete_emergency_contact(
    person: entities.Person,
):
    with pytest.raises(errors.CantDeleteEmergencyContact):
        person.add_contact(
            commands.AddContactCommand(
                id=vo.ContactId("contact-id-2"),
                name="another-contact",
                type=vo.ContactType.SOCIAL,
                relationship=vo.ContactRelationship.FRIEND,
                value="@friend",
                notes="notes",
                is_emergency=False,
                added_by=vo.UserId("admin"),
            )
        )

        person.delete_contact(
            commands.DeleteContactCommand(
                contact_id=person.emergency_contact.id,
                deleted_by=vo.UserId(id="user-id"),
            )
        )


def test_change_emergency_contact_successfully(person: entities.Person):
    # getting ids to use later in asserts
    initial_emergency_contact = person.emergency_contact
    latest_contact_id = vo.ContactId("contact-id-2")

    person.add_contact(
        commands.AddContactCommand(
            id=latest_contact_id,
            name="another-contact",
            type=vo.ContactType.SOCIAL,
            relationship=vo.ContactRelationship.FRIEND,
            value="@friend",
            notes="notes",
            is_emergency=False,
            added_by=vo.UserId("admin"),
        )
    )

    # although we've added a new contact, emergency contact remains the same
    assert person.emergency_contact.id == initial_emergency_contact.id

    # changing emergency contact
    person = person.change_emergency_contact(
        commands.ChangeEmergencyContactCommand(
            changed_by=vo.UserId("admin"), new_emergency_contact=latest_contact_id
        )
    )

    # new events have been added
    assert person._version == 4

    # and emergency contact has changed
    assert person.emergency_contact.id == latest_contact_id
    assert person.emergency_contact.is_emergency
    assert initial_emergency_contact.is_emergency == False
