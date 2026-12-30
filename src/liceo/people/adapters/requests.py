from datetime import datetime
from typing import Optional, Self

from pydantic import BaseModel, Field

from liceo.infra.domain.vo import Pagination
from liceo.security.common.adapters.requests import UserContextModel

from ..application import service
from ..domain import vo


class EmergencyContactRequest(BaseModel):
    type: vo.ContactType
    value: str = Field(max_length=20)
    relationship: vo.ContactRelationship
    name: str | None = Field(max_length=200)
    notes: str | None = Field(max_length=200)


class OfficialIdentificationRequest(BaseModel):
    type: vo.IdentificationType
    value: str = Field(max_length=50)
    expiration_date: datetime | None


class CreatePersonDetails(BaseModel):
    name: str = Field(max_length=100)
    surname: str = Field(max_length=200)
    # photo: str | None = None
    alias: str | None = Field(max_length=100)
    birthdate: datetime
    sex: vo.Sex
    genre: vo.Genre
    official_id: Optional[OfficialIdentificationRequest] = None
    emergency_contact: EmergencyContactRequest
    projects: list[str]
    responsible: str
    enrolled_at: datetime


class CreatePersonRequest(BaseModel):
    user: UserContextModel
    details: CreatePersonDetails

    def to_input(self) -> service.CreatePersonInput:
        return service.CreatePersonInput(
            name=self.details.name,
            surname=self.details.surname,
            alias=self.details.alias,
            birthdate=self.details.birthdate,
            sex=self.details.sex.value,
            genre=self.details.genre.value,
            official_id_type=(
                self.details.official_id.type.value
                if self.details.official_id
                else None
            ),
            official_id_value=(
                self.details.official_id.value if self.details.official_id else None
            ),
            official_id_expiration_date=(
                self.details.official_id.expiration_date
                if self.details.official_id
                else None
            ),
            emergency_contact_name=self.details.emergency_contact.name,
            emergency_contact_type=self.details.emergency_contact.type.value,
            emergency_contact_value=self.details.emergency_contact.value,
            emergency_contact_relationship=self.details.emergency_contact.relationship.value,
            emergency_contact_notes=self.details.emergency_contact.notes,
            projects=self.details.projects,
            responsible=self.details.responsible,
            created_by=self.user.id,
            enrolled_at=self.details.enrolled_at,
        )


class ChangePersonPhotoRequest(BaseModel):
    # def _create_photo(self, file: UploadFile | None):
    #     if (file):
    #         content = self.file.read()
    #         file_type = filetype.guess(content)
    #         return dtos.PhotoDTO(filename=self.file.filename,filetype=file_type, content=content)
    #     return None

    id: str
    filename: str
    filetype: str
    content: bytes
    changed_by: UserContextModel

    def to_input(self) -> service.ChangePersonPhotoInput:
        return service.ChangePersonPhotoInput(
            person_id=self.id,
            filename=self.filename,
            filetype=self.filetype,
            content=self.content,
            changed_by=self.changed_by.id,
        )


class FilteringPeopleRequest(BaseModel):
    max: int = Field(100, gt=0, le=100)
    page: int = Field(0, ge=0)
    name: str | None = None
    alias: str | None = None
    surname: str | None = None
    sex: vo.Sex | None = None
    genre: vo.Genre | None = None
    age_from: int | None = None
    age_to: int | None = None
    include_inactive: bool | None = None
    projects: list[str] = []
    responsibles: list[str] = []

    def to_pagination(self):
        return Pagination(self.max, self.page)

    def to_input(self):
        return service.FilterPeopleInput(
            name=self.name,
            surname=self.surname,
            alias=self.alias,
            sex=self.sex,
            genre=self.genre,
            age_from=self.age_from,
            age_to=self.age_to,
            include_inactive=self.include_inactive,
            projects=self.projects,
            responsibles=self.responsibles,
            pagination=self.to_pagination(),
        )


class UpdatePersonDetails(BaseModel):
    name: str = Field(max_length=100)
    surname: str = Field(max_length=200)
    alias: str | None = Field(max_length=100)
    birthdate: datetime
    sex: vo.Sex
    genre: vo.Genre
    responsible: str


class UpdateBasicDetailsRequest(BaseModel):
    user: UserContextModel
    person_id: str
    details: UpdatePersonDetails

    def to_input(self):
        return service.UpdateBasicDetailsInput(
            person_id=self.person_id,
            name=self.details.name,
            surname=self.details.surname,
            alias=self.details.alias,
            birthdate=self.details.birthdate,
            sex=self.details.sex.value,
            genre=self.details.genre.value,
            responsible=self.details.responsible,
            updated_by=self.user.id,
        )


class DownloadPhotoRequest(BaseModel):
    person_id: str
    downloaded_by: str

    def to_input(self):
        return service.PhotoDownloadInput(
            person_id=self.person_id, downloaded_by=self.downloaded_by
        )


class LoadBasicDetailsRequest(BaseModel):
    id: str

    def get_person_id(self) -> vo.PersonId:
        return vo.PersonId(self.id)


class GetContactsRequest(BaseModel):
    id: str

    def get_person_id(self) -> vo.PersonId:
        return vo.PersonId(self.id)


class ContactFields(BaseModel):
    name: str | None
    type: str
    is_emergency: bool
    relationship: str
    value: str
    notes: str | None


class AddContactRequest(ContactFields):
    person_id: str
    added_by: str

    def to_input(self) -> service.AddContactInput:
        return service.AddContactInput(
            person_id=self.person_id,
            added_by=self.added_by,
            name=self.name,
            type=self.type,
            is_emergency=self.is_emergency,
            relationship=self.relationship,
            value=self.value,
            notes=self.notes,
        )


class UpdateContactRequest(ContactFields):
    person_id: str
    contact_id: str
    updated_by: str

    def to_input(self) -> service.UpdateContactInput:
        return service.UpdateContactInput(
            person_id=self.person_id,
            updated_by=self.updated_by,
            name=self.name,
            type=self.type,
            is_emergency=self.is_emergency,
            relationship=self.relationship,
            value=self.value,
            notes=self.notes,
            contact_id=self.contact_id,
        )


class DeleteContactRequest(BaseModel):
    person_id: str
    contact_id: str

    def to_input(self) -> service.DeleteContactInput:
        return service.DeleteContactInput(
            person_id=self.person_id, contact_id=self.contact_id
        )


class ShowContactRequest(BaseModel):
    id: str
    contact_id: str

    def to_input(self):
        return service.GetContactInput(
            person_id=vo.PersonId(self.id), contact_id=vo.ContactId(self.contact_id)
        )


class ChangeEmergencyContactRequest(BaseModel):
    id: str
    contact_id: str
    changed_by: str

    def to_input(self) -> service.ChangeEmergencyContactInput:
        return service.ChangeEmergencyContactInput(
            person_id=vo.PersonId(self.id),
            contact_id=vo.ContactId(self.contact_id),
            changed_by=vo.UserId(self.changed_by),
        )


class GetNationalitiesRequest(BaseModel):
    person_id: str

    def to_vo(self) -> vo.PersonId:
        return vo.PersonId(self.person_id)


class NationalityFields(BaseModel):
    country_code: str
    country_name: str
    type: str
    use_birth_date: bool
    start_at: datetime
    ends_at: datetime
    notes: str | None

    def from_nationality(self, other: Self) -> Self:
        self.country_code = other.country_code
        self.country_name = other.country_name
        self.start_at = other.start_at
        self.ends_at = other.ends_at
        self.use_birth_date = other.use_birth_date
        self.notes = other.notes

        return self


class AddNationalityRequest(NationalityFields):
    added_by: str
    person_id: str

    def to_input(self) -> service.AddNationalityInput:
        return service.AddNationalityInput(
            person_id=vo.PersonId(self.person_id),
            added_by=vo.UserId(self.added_by),
            starts_at=self.starts_at,
            ends_at=self.ends_at,
            type=self.type,
            use_birth_date=self.use_birth_date,
            notes=self.notes,
        )


class UpdateNationalityRequest(NationalityFields):
    updated_by: str
    person_id: str
    nationality_id: str

    def to_input(self) -> service.UpdateNationalityInput:
        return service.UpdateNationalityInput(
            updated_by=vo.UserId(self.updated_by),
            person_id=vo.PersonId(self.person_id),
            nationality_id=vo.NationalityId(self.nationality_id),
            starts_at=self.starts_at,
            ends_at=self.ends_at,
            type=self.type,
            use_birth_date=self.use_birth_date,
            notes=self.notes,
        )


class GetNationalityRequest(BaseModel):
    person_id: str
    nationality_id: str

    def to_input(self) -> service.GetNationalityInput:
        return service.GetNationalityInput(
            person_id=vo.PersonId(self.person_id),
            nationality_id=vo.NationalityId(self.nationality_id),
        )


class DeleteNationalityRequest(BaseModel):
    deleted_by: str
    person_id: str
    nationality_id: str

    def to_input(self) -> service.DeleteNationalityInput:
        return service.DeleteNationalityInput(
            person_id=vo.PersonId(self.person_id),
            nationality_id=vo.NationalityId(self.nationality_id),
            deleted_by=vo.UserId(self.deleted_by),
        )
