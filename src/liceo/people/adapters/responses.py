from dataclasses import dataclass
from datetime import datetime

from fastapi import status
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, field_serializer

from liceo.infra.domain.vo import Paged

from ..application import dtos
from ..domain import entities, vo


class BaseResponse(BaseModel):

    @field_serializer("*", when_used="json")
    def serialize_datetime(self, value):
        if isinstance(value, datetime):
            return value.isoformat(timespec="seconds")
        return value


@dataclass
class PersonDetailsResponse:
    name: str
    surname: str


@dataclass
class EmergencyContactResponse:
    type: str
    value: str
    relationship: str
    notes: str | None
    name: str | None


@dataclass
class MainIdentificationResponse:
    type: str
    value: str


@dataclass
class CreatePersonResponse:
    id: str
    version: int
    details: PersonDetailsResponse
    emergency_contact: EmergencyContactResponse
    main_id: MainIdentificationResponse | None

    @staticmethod
    def from_person(person: entities.Person | None):
        if not person:
            return

        response = CreatePersonResponse(
            id=person.id.id,
            version=person._version,
            details=PersonDetailsResponse(
                name=person.basic_details.name, surname=person.basic_details.surname
            ),
            emergency_contact=EmergencyContactResponse(
                name=person.emergency_contact.name,
                type=person.emergency_contact.type.value,
                value=person.emergency_contact.value,
                relationship=person.emergency_contact.relationship.value,
                notes=person.emergency_contact.notes,
            ),
            main_id=None,
        )

        if person.main_id:
            response.main_id = MainIdentificationResponse(
                type=person.main_id.type, value=person.main_id.value
            )

        return response


@dataclass
class ListPeopleResponse:
    data: list[dtos.PersonDTO]
    total: int

    @staticmethod
    def from_dto(dto: Paged[dtos.PersonDTO]) -> "ListPeopleResponse":
        return ListPeopleResponse(data=dto.data, total=dto.total)


@dataclass
class ChangePersonResponse:
    person_id: str
    photo_id: str

    @staticmethod
    def from_person(person: entities.Person) -> "ChangePersonResponse":
        return ChangePersonResponse(person_id=person.id.id, photo_id=person.photo.id)


@dataclass
class UpdateBasicDetailsResponse:
    id: str
    version: int
    details: PersonDetailsResponse

    @staticmethod
    def from_entity(
        person: entities.Person | None,
    ) -> "UpdateBasicDetailsResponse | None":
        if person:
            return UpdateBasicDetailsResponse(
                id=person.id.id,
                version=person._version,
                details=PersonDetailsResponse(
                    name=person.basic_details.name, surname=person.basic_details.surname
                ),
            )


def from_dto_to_streaming_response(vo: vo.File | None) -> Response:
    if not vo:
        return Response(status_code=status.HTTP_404_NOT_FOUND)

    return StreamingResponse(vo.data, media_type=vo.content_type)


class LoadPersonResponse(BaseResponse):
    id: str
    name: str
    surname: str
    photo: str | None
    alias: str | None
    sex: str
    genre: str
    birthdate: datetime
    responsible: dtos.UserDTO

    def from_person(person: entities.Person | None):
        if not person:
            return None

        return LoadPersonResponse(
            id=person.id.id,
            name=person.basic_details.name,
            surname=person.basic_details.surname,
            photo=person.photo.id if person.photo else None,
            alias=person.basic_details.alias,
            sex=person.basic_details.sex.value,
            genre=person.basic_details.genre.value,
            birthdate=person.basic_details.birthdate,
            responsible=dtos.UserDTO(
                id=person.basic_details.responsible.id.id,
                full_name=person.basic_details.responsible.full_name,
            ),
        )


class ContactItemResponse(BaseResponse):
    id: str
    person_id: str
    name: str | None
    type: str
    relationship: str
    value: str
    notes: str | None
    is_emergency: bool

    @staticmethod
    def from_vo(contact: vo.Contact) -> "ContactItemResponse":
        return ContactItemResponse(
            id=contact.id.id,
            person_id=contact.person_id.id,
            name=contact.name,
            relationship=contact.relationship.value,
            type=contact.type.value,
            value=contact.value,
            notes=contact.notes,
            is_emergency=contact.is_emergency,
        )


class GetContactsResponse(BaseResponse):
    @staticmethod
    def from_vo(contacts: list[vo.Contact]) -> list[ContactItemResponse]:
        return [ContactItemResponse.from_vo(item) for item in contacts]


class CreateContactResponse(BaseModel):
    id: str

    @staticmethod
    def from_vo(id: vo.ContactId):
        return CreateContactResponse(id=id.id)


class UpdateContactResponse(BaseModel):
    id: str

    @staticmethod
    def from_vo(id: vo.ContactId):
        return UpdateContactResponse(id=id.id)


class DeleteContactResponse(BaseModel):
    id: str

    @staticmethod
    def from_vo(id: vo.ContactId):
        return DeleteContactResponse(id=id.id)


class ChangeEmergencyContactResponse(BaseModel):
    id: str

    @staticmethod
    def from_vo(id: vo.ContactId):
        return ChangeEmergencyContactResponse(id=id.id)


class NationalityIdResponse(BaseModel):
    id: str

    @staticmethod
    def from_vo(id: vo.NationalityId):
        return NationalityIdResponse(id=id.id)


class NationalityResponse(BaseModel):
    id: str
    country_code: str
    country_name: str
    type: str
    notes: str | None
    start_at: datetime
    ends_at: datetime | None

    @staticmethod
    def from_vo(entry: vo.Nationality):
        return NationalityResponse(
            id=entry.id,
            country_code=entry.country_code,
            country_name=entry.country_name,
            type=entry.type,
            notes=entry.notes,
            start_at=entry.start_at,
            ends_at=entry.ends_at,
        )


class GetNationalitiesResponse(BaseModel):
    @staticmethod
    def from_vo(nationalities: list[vo.Nationality]) -> list[NationalityResponse]:
        return [
            NationalityResponse.from_vo(nationality) for nationality in nationalities
        ]
