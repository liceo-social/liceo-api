from pydantic import BaseModel

from ..domain import vo


class Option(BaseModel, vo.Option):
    pass
