from dataclasses import dataclass
from datetime import datetime

from fastapi import status
from fastapi.responses import Response, StreamingResponse

from liceo.infra.domain.vo import Paged

from ..application import dtos
from ..domain import entities, vo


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


@dataclass
class LoadBasicDetailsResponse:
    id: str
    name: str
    surname: str
    alias: str | None
    sex: str
    genre: str
    birthdate: datetime

    def from_person(person: entities.Person | None):
        if not person:
            return None

        return LoadBasicDetailsResponse(
            id=person.id.id,
            name=person.basic_details.name,
            surname=person.basic_details.surname,
            alias=person.basic_details.alias,
            sex=person.basic_details.sex.value,
            genre=person.basic_details.genre.value,
            birthdate=person.basic_details.birthdate,
        )
