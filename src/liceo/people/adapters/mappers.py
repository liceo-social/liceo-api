from ..application import dtos, service
from ..domain import entities, vo


class Create:
    @staticmethod
    def create_person_contact_dto(person_id: str, dto: dtos.CreatePersonDTO):
        return dtos.CreatePersonContactDTO(
            person_id=person_id,
            is_emergency=True,
            type=dto.emergency_contact_type,
            value=dto.emergency_contact_value,
            relationship=dto.emergency_contact_relationship,
            notes=dto.emergency_contact_notes,
            created_by=dto.created_by,
        )

    @staticmethod
    def from_dto_to_create_person_command(
        id: vo.PersonId,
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
            emergency_contact=Create.from_dto_to_emergency_contact(input),
            projects=[vo.ProjectId(p) for p in input.projects],
            responsible=vo.UserId(input.responsible),
            is_responsible_from_projects=is_responsible_from_projects,
            created_by=vo.UserId(input.created_by),
        )

    @staticmethod
    def from_person_to_identification_dto(person: entities.Person):
        if not (person.main_id):
            return

        return dtos.CreatePersonIdentificationDTO(
            person_id=person.id.id,
            type=person.main_id.official_id_type,
            value=person.main_id.official_id_value,
            is_main_id=True,
            created_by=person.created_by,
            created_at=person.created_at,
            expiration_date=person.main_id.expiration_date,
        )

    @staticmethod
    def from_dto_to_emergency_contact(dto: dtos.CreatePersonDTO):
        return vo.EmergencyContact(
            type=vo.ContactType(dto.emergency_contact_type),
            value=dto.emergency_contact_value,
            relationship=vo.ContactRelationship(dto.emergency_contact_relationship),
            notes=dto.emergency_contact_notes,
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

    @staticmethod
    def from_person_to_create_emergency_dto(
        person: entities.Person,
    ) -> dtos.CreatePersonContactDTO:
        return dtos.CreatePersonContactDTO(
            person_id=person.id.id,
            type=person.emergency_contact.type.value,
            value=person.emergency_contact.value,
            created_by=person.created_by.id,
            is_emergency=True,
            relationship=person.emergency_contact.relationship.value,
            notes=person.emergency_contact.notes,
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

    def image_to_add_photo_command(
        image: vo.PersonFile,
    ) -> entities.Person.ChangePhotoCommand:
        return entities.Person.ChangePhotoCommand(
            photo=vo.PhotoId(id=image.id), changed_by=image.created_by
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
    def from_update_dto_to_cmd(
        dto: dtos.UpdateBasicDetailsDTO,
    ) -> entities.Person.UpdateBasicDetailsCommand:
        return entities.Person.UpdateBasicDetailsCommand(
            name=dto.name,
            surname=dto.surname,
            alias=dto.alias,
            birthdate=dto.birthdate,
            sex=vo.Sex(dto.sex),
            genre=vo.Genre(dto.genre),
            responsible=vo.UserId(dto.responsible),
            updated_by=vo.UserId(dto.updated_by),
        )
