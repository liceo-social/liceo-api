from dataclasses import dataclass, field
from datetime import datetime

from liceo.infra.domain.entities import AuditableAggregate
from liceo.infra.domain.error import ValidationError
from liceo.labs.sherlock.domain.entities import AggregateEvent

from ..domain import checks, vo


@dataclass(init=False)
class Person(AuditableAggregate[vo.PersonId, vo.UserId]):
    @dataclass
    class CreatePersonCommand(vo.BasicDetailsFields):
        id: vo.PersonId
        main_id: vo.Identification | None
        emergency_contact: vo.EmergencyContact
        projects: list[vo.ProjectId]
        is_responsible_from_projects: bool
        created_by: vo.UserId
        enrolled_at: datetime

        def has_projects(self) -> bool:
            return self.projects is not None and len(self.projects) > 0

    @dataclass(kw_only=True)
    class PersonCreated(AggregateEvent, vo.BasicDetailsFields):
        event_type: str = "PERSON_CREATED"
        main_id: vo.Identification | None
        emergency_contact: vo.EmergencyContact
        projects: list[vo.ProjectId]
        responsible: vo.UserId
        created_by: vo.UserId

        def handle(self, aggregate: "Person"):
            aggregate.mark_created_by(self.created_by)
            aggregate.basic_details = vo.BasicDetailsFields(
                name=self.name,
                surname=self.surname,
                alias=self.alias,
                birthdate=self.birthdate,
                sex=self.sex,
                genre=self.genre,
                responsible=vo.Responsible(id=self.responsible),
            )
            aggregate.emergency_contact = self.emergency_contact
            aggregate.main_id = self.main_id

            for project_id in self.projects:
                aggregate.projects.append(project_id)

    @dataclass(kw_only=True)
    class PersonEnrolled(AggregateEvent):
        event_type: str = "PERSON_ENROLLED"
        person_id: vo.PersonId
        enrolled_by: vo.UserId
        enrolled_at: datetime

        def handle(self, aggregate: "Person"):
            aggregate.enrollment = vo.Enrollment(
                enrolled_at=self.enrolled_at,
                enrolled_by=self.enrolled_by,
                disenrolled_at=None,
                disenrolled_by=None,
                disenrolled_approved_by=None,
                disenrolled_code=None,
                disenrolled_notes=None,
            )

    @dataclass
    class ChangePhotoCommand:
        photo: vo.PhotoId
        changed_by: vo.UserId

    @dataclass(kw_only=True)
    class PhotoChanged(AggregateEvent):
        event_type: str = "PERSON_PHOTO_ADDED"
        photo: vo.PhotoId
        changed_by: vo.UserId

        def handle(self, aggregate: "Person"):
            aggregate.mark_updated_by(self.changed_by)
            aggregate.photo = self.photo

    @dataclass
    class UpdateBasicDetailsCommand(vo.BasicDetailsFields):
        updated_by: vo.UserId

    @dataclass(kw_only=True)
    class BasicDetailsUpdated(AggregateEvent, vo.BasicDetailsFields):
        event_type: str = "BASIC_DETAILS_UPDATED"
        updated_by: vo.UserId

        def handle(self, aggregate: "Person"):
            aggregate.mark_updated_by(self.updated_by)
            aggregate.basic_details = vo.BasicDetailsFields(
                name=self.name,
                surname=self.surname,
                alias=self.alias,
                birthdate=self.birthdate,
                sex=self.sex,
                genre=self.genre,
                responsible=vo.Responsible(id=self.responsible),
            )

    enrollment: vo.Enrollment
    emergency_contact: vo.EmergencyContact
    basic_details: vo.BasicDetails
    photo: vo.PhotoId
    main_id: vo.Identification | None = field(default=None)
    projects: list[vo.ProjectId] = field(default_factory=list)

    def __init__(self, id: vo.PersonId, version: int = 0):
        super().__init__(id)
        self._version = version
        self.projects = []
        self.main_id = None

    @staticmethod
    def create(cmd: CreatePersonCommand):
        checks.check_basic_details(cmd)

        if not cmd.has_projects():
            raise ValidationError(field="projects")

        if not cmd.is_responsible_from_projects:
            raise ValidationError(field="responsible.not_coordinator")

        if not cmd.emergency_contact:
            raise ValidationError(field="emergency_contact")

        if not cmd.enrolled_at:
            raise ValidationError(field="enrolled_at")

        person = Person(cmd.id).append(
            Person.PersonCreated(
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
        )

        return person.append(
            Person.PersonEnrolled(
                event_by=cmd.created_by,
                person_id=person.id,
                enrolled_by=cmd.created_by,
                enrolled_at=cmd.enrolled_at,
            )
        )

    def change_photo(self, cmd: ChangePhotoCommand):
        return self.append(
            Person.PhotoChanged(
                event_by=cmd.changed_by, changed_by=cmd.changed_by, photo=cmd.photo
            )
        )

    def update_basic_details(self, cmd: UpdateBasicDetailsCommand):
        checks.check_basic_details(cmd)

        if not cmd.responsible:
            raise ValidationError(field="responsible")

        return self.append(
            Person.BasicDetailsUpdated(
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
        )

    @property
    def active(self) -> bool:
        return self.enrollment.disenrolled_at is not None

    @property
    def aggregate_type(self) -> str:
        return "PERSON"
