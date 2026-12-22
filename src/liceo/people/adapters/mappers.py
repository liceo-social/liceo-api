from datetime import datetime

from ..application import dtos, service
from ..domain import entities, vo


class Create:
    @staticmethod
    def create_person_contact_input(person_id: str, input: service.CreatePersonInput):
        return dtos.CreatePersonContactDTO(
            person_id=person_id,
            is_emergency=True,
            name=input.emergency_contact_name,
            type=input.emergency_contact_type,
            value=input.emergency_contact_value,
            relationship=input.emergency_contact_relationship,
            notes=input.emergency_contact_notes,
            created_by=input.created_by,
        )

    @staticmethod
    def from_input_to_create_person_command(
        id: vo.PersonId,
        contact_id: vo.ContactId,
        input: service.CreatePersonInput,
        is_responsible_from_projects: bool,
    ):
        return entities.Person.CreatePersonCommand(
            id=id,
            name=input.name,
            surname=input.surname,
            alias=input.alias,
            birthdate=input.birthdate,
            sex=vo.Sex(input.sex),
            genre=vo.Genre(input.genre),
            main_id=vo.Identification(
                type=input.official_id_type,
                value=input.official_id_value,
                expiration_date=input.official_id_expiration_date,
            ),
            emergency_contact=Create.from_dto_to_emergency_contact(input, contact_id),
            projects=[vo.ProjectId(p) for p in input.projects],
            responsible=vo.UserId(input.responsible),
            is_responsible_from_projects=is_responsible_from_projects,
            created_by=vo.UserId(input.created_by),
            enrolled_at=input.enrolled_at,
        )

    @staticmethod
    def from_dto_to_emergency_contact(
        input: service.CreatePersonInput, contact_id: vo.ContactId
    ):
        return vo.Contact(
            id=contact_id,
            person_id=None,
            name=input.emergency_contact_name,
            type=vo.ContactType(input.emergency_contact_type),
            is_emergency=True,
            value=input.emergency_contact_value,
            relationship=vo.ContactRelationship(input.emergency_contact_relationship),
            notes=input.emergency_contact_notes,
            created_by=vo.UserId(input.created_by),
            created_at=datetime.now(),
        )

    @staticmethod
    def create_person_identification_dto(
        person: entities.Person,
    ) -> dtos.CreatePersonIdentificationDTO | None:
        return dtos.CreatePersonIdentificationDTO(
            person_id=person.id.id,
            type=person.main_id.type,
            value=person.main_id.value,
            expiration_date=person.main_id.expiration_date,
            created_by=person.created_by.id,
            created_at=person.created_at,
            is_main_id=True,
        )

    def from_person_to_image_dto(
        photo: dtos.ChangePersonPhotoDTO, path: str, person: entities.Person
    ) -> dtos.AddPersonFileDTO:
        return dtos.AddPersonFileDTO(
            person_id=person.id.id,
            filename=photo.filename,
            path=path,
            filetype=photo.filetype,
            created_by=person.created_by.id,
            created_at=person.created_at,
            last_updated_at=person.last_updated_at,
            last_updated_by=person.last_updated_by,
        )


class Edit:
    @staticmethod
    def photo_file_to_change_photo_cmd(
        photo_file: vo.PersonFile,
    ) -> entities.Person.ChangePhotoCommand:
        return entities.Person.ChangePhotoCommand(
            photo=vo.PhotoId(id=photo_file.id), changed_by=photo_file.created_by
        )

    @staticmethod
    def from_update_input_to_cmd(
        input: service.UpdateBasicDetailsInput,
    ) -> entities.Person.UpdateBasicDetailsCommand:
        return entities.Person.UpdateBasicDetailsCommand(
            name=input.name,
            surname=input.surname,
            alias=input.alias,
            birthdate=input.birthdate,
            sex=vo.Sex(input.sex),
            genre=vo.Genre(input.genre),
            responsible=vo.UserId(input.responsible),
            updated_by=vo.UserId(input.updated_by),
        )
