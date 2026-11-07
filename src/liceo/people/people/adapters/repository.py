from shortuuid import uuid
from liceo.labs.db.sql import SQLRepository
from liceo.people.people.domain.entities import Person
from liceo.people.people.domain.vo import PersonId
from liceo.infra.domain.vo import Paged

from ..application import repository, dtos
from ..domain import entities
from ..adapters import mappers

class SQLPersonRepository(repository.PersonRepository, SQLRepository):
    def generate_id(self) -> PersonId:
        return PersonId(id=uuid())

    def save_person(self, person: Person) -> Person | None:
        sql = self.resolve_sql(self.save_person)
        self._get_connection().execute(
            sql=sql,
            params={
                "id": person.id,
                "version": person._version,
                "name": person.basic_details.name,
                "surname": person.basic_details.surname,
                "photo": person.basic_details.photo,
                "alias": person.basic_details.alias,
                "birthdate": person.basic_details.birthdate,
                "sex": person.basic_details.sex,
                "genre": person.basic_details.genre,
                "responsible_id": person.responsible.id,
                "created_at": person.created_at,
                "created_by": person.created_by.id,
            }
        )
        return person

    def filter_people(self, filter: dtos.FilterPeopleDTO) -> Paged[dtos.PersonDTO]:
        sql = self.resolve_sql(self.filter_people)
        params: dict = {
            "offset": filter.pagination.get_offset(),
            "max": filter.pagination.max
        }

        if (filter.name is not None):
            params.update({"name": f"%{filter.name}%"})

        sql = self.sql_optimize(sql, params, {"created_at": False})
        result = self._get_connection().all(
            sql,
            params=params
        )

        data = list(map(mappers.Filter.map_to_person, result))
        total_count = result[0]["total_count"]

        return Paged(total=0 if len(result) == 0 else total_count, data=data)


class SQLPeopleImagesRepository(repository.PeopleImagesRepository, SQLRepository):
    def save_person_image(self, dto: dtos.UpsertPeopleImageDTO) -> None:
        sql = self.resolve_sql(self.save_person_image)
        params = params = {
            "person_id": dto.person_id,
            "storage_id": dto.photo_id,
            "dimension": dto.dimension,
            "created_at": dto.created_at,
            "created_by": dto.created_by,
            "last_updated_by": dto.last_updated_by,
            "last_updated_at": dto.last_updated_at
        }
        print(params)
        self._get_connection().execute(sql, params)