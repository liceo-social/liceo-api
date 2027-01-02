from datetime import datetime
from . import commands, events, vo


def to_person_created_event(cmd: commands.CreatePersonCommand) -> events.PersonCreated:
    return events.PersonCreated(
        event_by=cmd.created_by,
        created_by=cmd.created_by,
        name=cmd.name,
        surname=cmd.surname,
        alias=cmd.alias,
        birthdate=cmd.birthdate,
        sex=cmd.sex,
        genre=cmd.genre,
        main_id=cmd.main_id,
        emergency_contact=cmd.emergency_contact,
        responsible=cmd.responsible,
        projects=cmd.projects,
    )


def to_person_enrolled_event(
    cmd: commands.CreatePersonCommand,
) -> events.PersonEnrolled:
    return events.PersonEnrolled(
        event_by=cmd.created_by,
        person_id=cmd.id,
        enrolled_by=cmd.created_by,
        enrolled_at=cmd.enrolled_at,
    )


def to_photo_changed_event(cmd: commands.ChangePhotoCommand) -> events.PhotoChanged:
    return events.PhotoChanged(
        event_by=cmd.changed_by, changed_by=cmd.changed_by, photo=cmd.photo
    )


def to_basic_details_updated_event(
    cmd: commands.UpdateBasicDetailsCommand,
) -> events.BasicDetailsUpdated:
    return events.BasicDetailsUpdated(
        name=cmd.name,
        surname=cmd.surname,
        alias=cmd.alias,
        birthdate=cmd.birthdate,
        sex=cmd.sex,
        genre=cmd.genre,
        responsible=cmd.responsible,
        updated_by=cmd.updated_by,
        event_by=cmd.updated_by,
    )


def to_contact_added_event(cmd: commands.AddContactCommand) -> events.ContactAdded:
    return events.ContactAdded(
        id=cmd.id,
        name=cmd.name,
        is_emergency=cmd.is_emergency,
        type=cmd.type,
        relatioship=cmd.relationship,
        value=cmd.value,
        notes=cmd.notes,
        event_by=cmd.added_by,
        added_by=cmd.added_by,
    )


def to_emergency_contact_changed_when_adding_contact(
    previous_contact_id: vo.ContactId, cmd: commands.AddContactCommand
) -> events.EmergencyContactChanged:
    return events.EmergencyContactChanged(
        changed_by=cmd.added_by,
        new_emergency_contact=cmd.id,
        previous_emergency_contact=previous_contact_id,
        event_by=cmd.added_by,
    )


def to_contact_deleted_event(
    cmd: commands.DeleteContactCommand,
) -> events.ContactDeleted:
    return events.ContactDeleted(
        contact_id=cmd.contact_id,
        deleted_by=cmd.deleted_by,
        event_by=cmd.deleted_by,
    )


def to_contact_updated_event(
    cmd: commands.UpdateContactCommand,
) -> events.ContactUpdated:
    return events.ContactUpdated(
        contact_id=cmd.contact_id,
        name=cmd.name,
        value=cmd.value,
        type=cmd.type,
        relationship=cmd.relationship,
        is_emergency=cmd.is_emergency,
        notes=cmd.notes,
        event_by=cmd.updated_by,
        updated_by=cmd.updated_by,
    )


def to_emergency_contact_changed_when_updating_contact(
    previous_id: vo.ContactId, cmd: commands.UpdateContactCommand
) -> events.EmergencyContactChanged:
    return events.EmergencyContactChanged(
        changed_by=cmd.updated_by,
        new_emergency_contact=cmd.contact_id,
        previous_emergency_contact=previous_id,
        event_by=cmd.updated_by,
    )


def to_emergency_contact_changed(
    current_id: vo.ContactId,
    next_id: vo.ContactId,
    cmd: commands.ChangeEmergencyContactCommand,
) -> events.EmergencyContactChanged:
    return events.EmergencyContactChanged(
        changed_by=cmd.changed_by,
        event_by=cmd.changed_by,
        previous_emergency_contact=current_id,
        new_emergency_contact=next_id,
    )


def to_nationality_added_event(
    cmd: commands.AddNationalityCommand, default_starts_date: datetime | None
) -> events.NationalityAdded:
    return events.NationalityAdded(
        id=cmd.id,
        start_at=cmd.resolve_starts_date(default_starts_date),
        ends_at=cmd.ends_at,
        added_by=cmd.added_by,
        country_name=cmd.country_name,
        country_code=cmd.country_code,
        type=cmd.type,
        notes=cmd.notes,
        event_by=cmd.added_by,
    )


def to_nationality_updated_event(
    cmd: commands.UpdateNationalityCommand, default_starts_date: datetime | None
) -> events.NationalityUpdated:
    return events.NationalityUpdated(
        id=cmd.id,
        start_at=cmd.resolve_starts_date(default_starts_date),
        ends_at=cmd.ends_at,
        country_name=cmd.country_name,
        country_code=cmd.country_code,
        type=cmd.type,
        updated_by=cmd.updated_by,
        event_by=cmd.updated_by,
    )
