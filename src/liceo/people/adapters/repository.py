from datetime import datetime

from typing import override
from dateutil.relativedelta import relativedelta
from shortuuid import uuid

from liceo.infra.domain.vo import Paged
from liceo.labs.db.sql import SQLRepository, sql
from liceo.labs.sherlock.domain.collections import TrackedCollection

from ..application import dtos, repository
from ..domain import entities, vo


class RowMapper:
    @staticmethod
    def from_row_to_person(row: dict | None) -> entities.Person | None:
        if not row:
            return

        person = entities.Person(id=vo.PersonId(id=row["id"]), version=row["version"])
        photo_id = row["photo"]
        person.photo = vo.PhotoId(id=photo_id) if photo_id else None
        person.basic_details = vo.BasicDetailsFields(
            name=row["name"],
            surname=row["surname"],
            alias=row["alias"],
            birthdate=row["birthdate"],
            sex=vo.Sex(row["sex"]),
            genre=vo.Genre(row["genre"]),
            responsible=vo.Responsible(
                id=vo.UserId(id=row["responsible_id"]),
                full_name=row["responsible_name"],
            ),
        )
        person.set_created(vo.UserId(id=row["created_by"]), row["created_at"])

        updated_by = row.get("last_updated_by", None)
        if updated_by:
            person.set_updated(vo.UserId(id=updated_by), row["last_updated_at"])

        return person

    @staticmethod
    def map_to_person_dto(row: dict) -> dtos.PersonDTO:
        return dtos.PersonDTO(
            id=row["id"],
            photo=row["photo"],
            full_name=row["full_name"],
            active=row["active"],
            age=row["age"],
            created_at=row["created_at"],
            created_by=row["created_by"],
            responsible=dtos.UserDTO(
                id=row["responsible_id"], full_name=row["responsible_name"]
            ),
        )

    @staticmethod
    def from_row_to_metadata(row: dict | None) -> vo.FileMetadata | None:
        if not row:
            return
        return vo.FileMetadata(id=row["id"], path=row["path"], filetype=row["filetype"])

    @staticmethod
    def from_row_to_contact(row: dict | None) -> vo.Contact | None:
        if not row:
            return

        return vo.Contact(
            id=vo.ContactId(id=row["id"]),
            person_id=vo.PersonId(id=row["person_id"]),
            name=row["name"],
            type=vo.ContactType(row["type"]),
            relationship=vo.ContactRelationship(row["relationship"]),
            is_emergency=row["is_emergency"],
            value=row["value"],
            notes=row["notes"],
            created_by=vo.UserId(row["created_by"]),
            created_at=row["created_at"],
        )

    @staticmethod
    def from_row_list_to_contacts(
        rows: list[dict],
    ) -> TrackedCollection[vo.Contact, vo.ContactId]:
        return TrackedCollection(
            items=[RowMapper.from_row_to_contact(item) for item in rows]
        )

    @staticmethod
    def from_row_list_to_project_ids(rows: list[dict]) -> list[vo.ProjectId]:
        return [vo.ProjectId(row["ids"]) for row in rows]

    def from_row_to_enrollment(row: dict) -> vo.Enrollment:
        return vo.Enrollment(
            enrolled_at=row["enrolled_at"],
            enrolled_by=vo.UserId(row["enrolled_by"]),
            disenrolled_at=row.get("disenrolled_at", None),
            disenrolled_by=(
                vo.UserId(row.get("disenrolled_by"))
                if row.get("disenrolled_by", None)
                else None
            ),
            disenrolled_approved_by=row.get("disenrolled_approved_by", None),
            disenrolled_code=row.get("disenrolled_code", None),
            disenrolled_notes=row.get("disenrolled_notes", None),
        )

    @staticmethod
    def from_row_to_nationality(row: dict | None) -> vo.Nationality | None:
        if not row:
            return

        return vo.Nationality(
            id=vo.NationalityId(row["id"]),
            person_id=vo.PersonId(row["person_id"]),
            country_code=row["country_code"],
            country_name=row["country_name"],
            type=row["type"],
            notes=row["notes"],
            start_at=row["starts_at"],
            ends_at=row["ends_at"],
        )

    @staticmethod
    def from_row_list_to_nationalities(
        rows: list[dict],
    ) -> TrackedCollection[vo.Nationality, vo.NationalityId]:
        return TrackedCollection(
            items=[RowMapper.from_row_to_nationality(row) for row in rows]
        )


class SQLPersonRepository(repository.PersonRepository, SQLRepository):
    @sql(RowMapper.from_row_list_to_project_ids)
    def find_all_project_ids_by_person_id(self, id: vo.PersonId) -> list[vo.ProjectId]:
        return []

    @sql(RowMapper.from_row_to_enrollment)
    def find_current_enrollment_by_person_id(self, id: vo.PersonId) -> vo.Enrollment:
        pass

    def load(self, id: vo.PersonId) -> entities.Person | None:
        row = self._get_connection().one(
            sql=self.resolve_sql(self.load), params={"id": id.id}
        )

        if not row:
            return None

        person = RowMapper.from_row_to_person(row)
        person.contacts = self.find_all_contacts_by_person(id)
        person.projects = self.find_all_project_ids_by_person_id(id)
        person.enrollment = self.find_current_enrollment_by_person_id(id)
        person.nationalities = self.find_all_nationalities_by_person(id)

        return person

    def generate_person_id(self) -> vo.PersonId:
        return vo.PersonId(id=uuid())

    def generate_person_file_id(self):
        return vo.PhotoId(id=uuid())

    def save_person(self, person: entities.Person) -> entities.Person | None:
        sql = self.resolve_sql(self.save_person)
        self._get_connection().execute(
            sql=sql,
            params={
                "id": person.id.id,
                "version": person._version,
                "name": person.basic_details.name,
                "surname": person.basic_details.surname,
                "alias": person.basic_details.alias,
                "birthdate": person.basic_details.birthdate,
                "sex": person.basic_details.sex,
                "genre": person.basic_details.genre,
                "responsible_id": person.basic_details.responsible.id,
                "created_at": person.created_at,
                "created_by": person.created_by.id,
            },
        )
        return person

    def filter_people(self, filter: dtos.FilterPeopleDTO) -> Paged[dtos.PersonDTO]:
        params: dict = {
            "offset": filter.pagination.get_offset(),
            "max": filter.pagination.max,
        }

        if filter.name:
            params.update({"name": f"%{filter.name}%"})

        if filter.surname:
            params.update({"surname": f"%{filter.surname}%"})

        if filter.alias:
            params.update({"alias": f"%{filter.alias}%"})

        if filter.sex:
            params.update({"sex": filter.sex.value})

        if filter.genre:
            params.update({"genre": filter.genre.value})

        current_datetime = datetime.now()

        if filter.age_from and filter.age_from >= 0:
            params.update(
                {"age_from": current_datetime - relativedelta(years=filter.age_from)}
            )

        if filter.age_to and filter.age_to >= 0:
            params.update(
                {"age_to": current_datetime - relativedelta(years=filter.age_to)}
            )

        if not filter.include_inactive:
            params.update({"active": True})

        if filter.responsibles:
            params.update({"responsible_ids": filter.responsibles})

        if filter.projects:
            params.update({"project_ids": filter.projects})

        result = self._get_connection().all(
            sql=self.resolve_sql(self.filter_people),
            params=params,
            expand_params=True,
            order_by={"created_at": False},
        )

        data = list(map(RowMapper.map_to_person_dto, result))
        total_count = result[0]["total_count"] if len(result) > 0 else 0

        return Paged(total=total_count, data=data)

    def add_person_file(self, dto: dtos.AddPersonFileDTO) -> vo.PersonFile:
        sql = self.resolve_sql(self.add_person_file)
        id = self.generate_person_file_id()
        params = params = {
            "id": id.id,
            "person_id": dto.person_id,
            "path": dto.path,
            "filename": dto.filename,
            "filetype": dto.filetype,
            "created_at": dto.created_at,
            "created_by": dto.created_by,
            "last_updated_by": dto.last_updated_by,
            "last_updated_at": dto.last_updated_at,
        }
        self._get_connection().execute(sql, params)
        return vo.PersonFile(
            id=id.id,
            filename=dto.filename,
            path=dto.path,
            person_id=vo.PersonId(dto.person_id),
            created_by=vo.UserId(dto.created_by),
        )

    def generate_identification_id(self) -> vo.PersonIdentificationId:
        return vo.PersonIdentificationId(id=uuid())

    def save_person_identification(
        self, identification: dtos.CreatePersonIdentificationDTO
    ) -> vo.PersonIdentificationId | None:
        sql = self.resolve_sql(self.save_person_identification)
        id = self.generate_identification_id()
        self._get_connection().execute(
            sql=sql,
            params={
                "id": id.id,
                "type": identification.type,
                "value": identification.value,
                "person_id": identification.person_id,
                "created_at": identification.created_at,
                "created_by": identification.created_by,
            },
        )
        return id

    def generate_contact_id(self) -> vo.ContactId:
        return vo.ContactId(id=uuid())

    def save_person_contact(self, contact: vo.Contact) -> vo.ContactId | None:
        sql = self.resolve_sql(self.save_person_contact)
        self._get_connection().execute(
            sql=sql,
            params={
                "id": contact.id.id,
                "name": contact.name,
                "type": contact.type.value,
                "value": contact.value,
                "relationship": contact.relationship.value,
                "notes": contact.notes,
                "person_id": contact.person_id.id,
                "is_emergency": contact.is_emergency,
                "created_at": datetime.now(),
                "created_by": contact.created_by.id,
            },
        )
        return contact.id

    def update_person_photo(
        self, version: int, person_id: str, photo_id: str
    ) -> vo.PersonId:
        self._get_connection().execute(
            sql=self.resolve_sql(self.update_person_photo),
            params={"version": version, "person_id": person_id, "photo_id": photo_id},
        )
        return vo.PersonId(id=person_id)

    def update_person_basic_details(self, person: entities.Person) -> entities.Person:
        sql = self.resolve_sql(self.update_person_basic_details)
        self._get_connection().execute(
            sql=sql,
            params={
                "id": person.id.id,
                "version": person._version,
                "name": person.basic_details.name,
                "surname": person.basic_details.surname,
                "alias": person.basic_details.alias,
                "birthdate": person.basic_details.birthdate,
                "sex": person.basic_details.sex,
                "genre": person.basic_details.genre,
                "responsible_id": person.basic_details.responsible.id,
                "last_updated_at": person.last_updated_at,
                "last_updated_by": person.last_updated_by.id,
            },
        )
        return person

    @sql(RowMapper.from_row_to_metadata)
    def find_person_photo(self, person_id: str) -> vo.FileMetadata | None:
        pass

    def generate_enrollment_id(self) -> vo.EnrollmentId:
        return vo.EnrollmentId(id=uuid())

    def save_person_enrollment(
        self, person: entities.Person, enrollment: vo.Enrollment
    ) -> vo.Enrollment:
        self._get_connection().execute(
            sql=self.resolve_sql(self.save_person_enrollment),
            params={
                "id": self.generate_enrollment_id().id,
                "person_id": person.id.id,
                "enrolled_at": enrollment.enrolled_at,
                "enrolled_by": enrollment.enrolled_by.id,
            },
        )
        return enrollment

    def find_all_contacts_by_person(self, person_id: vo.PersonId) -> list[vo.Contact]:
        rows = self._get_connection().all(
            sql=self.resolve_sql(self.find_all_contacts_by_person),
            params={"person_id": person_id.id},
            optimize_params=False,
        )

        return RowMapper.from_row_list_to_contacts(rows)

    def find_contact_by_person_and_id(
        self, person_id: str, contact_id: str
    ) -> vo.Contact | None:
        row = self._get_connection().one(
            sql=self.resolve_sql(self.find_contact_by_person_and_id),
            params={"person_id": person_id, "id": contact_id},
            optimize_params=False,
        )

        return RowMapper.from_row_to_contact(row)

    def delete_person_contact(
        self, person_id: vo.PersonId, contact_id: vo.ContactId
    ) -> vo.ContactId:
        self._get_connection().execute(
            sql=self.resolve_sql(self.delete_person_contact),
            params={"person_id": person_id.id, "contact_id": contact_id.id},
        )

        return contact_id

    def update_person_metadata(self, person: entities.Person) -> entities.Person:

        self._get_connection().execute(
            sql=self.resolve_sql(self.update_person_metadata),
            params={
                "id": person.id.id,
                "last_updated_by": person.last_updated_by.id,
                "last_updated_at": person.last_updated_at,
                "version": person._version,
            },
            optimize_params=False,
        )
        return person

    @override
    def generate_nationality_id(self) -> vo.NationalityId:
        return vo.NationalityId(id=uuid())

    @override
    def find_nationality_by_person_and_id(
        self, person_id: vo.PersonId, nationality_id: vo.NationalityId
    ) -> vo.Nationality | None:
        row = self._get_connection().one(
            sql=self.resolve_sql(self.find_nationality_by_person_and_id),
            params={"person_id": person_id.id, "id": nationality_id.id},
            optimize_params=False,
        )

        return RowMapper.from_row_to_nationality(row)

    @override
    def find_all_nationalities_by_person(
        self, person_id: vo.PersonId
    ) -> list[vo.Nationality]:
        rows = self._get_connection().all(
            sql=self.resolve_sql(self.find_all_nationalities_by_person),
            params={"person_id": person_id.id},
            optimize_params=False,
        )

        return RowMapper.from_row_list_to_nationalities(rows)

    @override
    def save_nationality(
        self, nationality: vo.Nationality, produced_by: vo.UserId
    ) -> vo.NationalityId:
        self._get_connection().insert(
            sql=self.resolve_sql(self.save_nationality),
            params={
                "id": nationality.id.id,
                "person_id": nationality.person_id.id,
                "country_code": nationality.country_code,
                "country_name": nationality.country_name,
                "type": nationality.type,
                "notes": nationality.notes,
                "starts_at": nationality.start_at,
                "ends_at": nationality.ends_at,
                "created_by": produced_by.id,
                "created_at": datetime.now(),
                "last_updated_by": produced_by.id,
                "last_updated_at": datetime.now(),
            },
            optimize_params=False,
        )

        return nationality.id

    @override
    def delete_person_nationality(
        self, nationality: vo.Nationality
    ) -> vo.NationalityId:
        self._get_connection().execute(
            sql=self.resolve_sql(self.delete_person_nationality),
            params={"person_id": nationality.person_id.id, "id": nationality.id.id},
            optimize_params=False,
        )

        return nationality.id
