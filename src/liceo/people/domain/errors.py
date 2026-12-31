from liceo.infra.domain.error import I18Error, NotFoundError


class PersonNotFound(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Person")


class ContactNotFound(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Contact")


class ThereMustBeAtLeastOneContact(I18Error):
    def __init__(self):
        super().__init__(
            code="person.error.contacts.at_least_one",
            message="the person must have at least one contact",
        )


class CantDeleteEmergencyContact(I18Error):
    def __init__(self):
        super().__init__(
            code="person.error.contacts.cant_delete_emergency",
            message="can't delete emergency contact",
        )


class NationalityRequiresStartDate(I18Error):
    def __init__(self):
        super().__init__(
            code="person.nationality.error.nationality_requires_start_date",
            message="nationality requires start date",
        )


class NationalityNotFound(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Nationality")
