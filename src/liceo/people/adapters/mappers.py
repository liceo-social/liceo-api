from fastapi import status
from fastapi.responses import Response, StreamingResponse

from liceo.projects.application.dtos import AddMemberToProjectsDTO

from ..application import dtos
from ..domain import entities, vo


class Load:
    @staticmethod
    def from_row_to_person(row: dict | None) -> entities.Person | None:
        if not row:
            return

        person = entities.Person(id=vo.PersonId(id=row["id"]), _version=row["version"])
        photo_id = row["photo"]
        person.photo = vo.PhotoId(id=photo_id) if photo_id else None
        person.basic_details = (
            vo.BasicDetails(
                name=row["name"],
                surname=row["surname"],
                alias=row["alias"],
                birthdate=row["birthdate"],
                sex=vo.Sex(row["sex"]),
                genre=vo.Genre(row["genre"]),
            ),
        )
        person.responsible = vo.UserId(id=row["responsible_id"])
        person.set_created(vo.UserId(id=row["created_by"]), row["created_at"])

        updated_by = row.get("last_updated_by", None)
        if updated_by:
            person.set_updated(vo.UserId(id=updated_by), row["last_updated_at"])

        return person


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
        id: vo.PersonId, dto: dtos.CreatePersonDTO, is_responsible_from_projects: bool
    ):
        return entities.Person.CreatePersonCommand(
            id=id,
            name=dto.name,
            surname=dto.surname,
            alias=dto.alias,
            birthdate=dto.birthdate,
            sex=vo.Sex(dto.sex),
            genre=vo.Genre(dto.genre),
            main_id=vo.Identification(
                type=dto.official_id_type,
                value=dto.official_id_value,
                expiration_date=dto.official_id_expiration_date,
            ),
            emergency_contact=Create.from_dto_to_emergency_contact(dto),
            projects=[vo.ProjectId(p) for p in dto.projects],
            responsible=vo.UserId(dto.responsible),
            is_responsible_from_projects=is_responsible_from_projects,
            created_by=vo.UserId(dto.created_by),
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

    def add_member_to_projects_dto(
        person: entities.Person, project_ids: list[str]
    ) -> AddMemberToProjectsDTO:
        return AddMemberToProjectsDTO(
            project_ids=project_ids,
            person_id=person.id.id,
            created_by=person.responsible.id,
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


class Filter:
    @staticmethod
    def map_to_person_dto(row: dict) -> dtos.PersonDTO:
        return dtos.PersonDTO(
            id=row["id"],
            photo=row["photo"],
            full_name=row["full_name"],
            active=row.get("active", True),  # TODO
            age=row["age"],
            created_at=row["created_at"],
            created_by=row["created_by"],
            responsible=dtos.UserDTO(
                id=row["responsible_id"], full_name=row["responsible_name"]
            ),
        )


class Files:
    @staticmethod
    def from_row_to_metadata(row: dict) -> vo.FileMetadata:
        return vo.FileMetadata(id=row["id"], path=row["path"], filetype=row["filetype"])
