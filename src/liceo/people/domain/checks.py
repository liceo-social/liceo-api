from liceo.infra.domain.error import ValidationError

from ..domain import vo


def check_basic_details(details: vo.BasicDetailsFields):
    if not (details.name and details.name.strip()):
        raise ValidationError(field="basic_details.name")

    if not (details.surname and details.surname.strip()):
        raise ValidationError(field="basic_details.surname")

    if details.alias is not None and not details.alias.strip():
        raise ValidationError(field="basic_details.alias")

    if not details.birthdate:
        raise ValidationError(field="basic_details.birthdate")

    if not details.sex:
        raise ValidationError(field="basic_details.sex")

    if not details.genre:
        raise ValidationError(field="basic_details.genre")

    if not details.responsible:
        raise ValidationError(field="responsible")
