from typing import Annotated

from fastapi import Depends

from ..adapters import service
from ..application.service import MasterService

MasterServiceDependency = Annotated[MasterService, Depends(service.LocalMasterService)]
