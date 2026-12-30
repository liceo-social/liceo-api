import json
import sys
from pathlib import Path

from ..application.service import MasterService
from ..domain import vo


class LocalMasterService(MasterService):
    def _module_pointer(self):
        pass

    def _resolve_file(self, name: str):
        module_name = self._module_pointer.__module__
        module = sys.modules.get(module_name)
        if module is None or not module.__file__:
            raise Exception(f"module {module_name} not loaded or invalid")

        module_path = Path(module.__file__).parent
        file_path = module_path / "data" / name

        if not file_path.is_file():
            raise Exception(f"file {file_path} does not exist")

        return file_path

    def _read_options_from_file(self, name: str):
        with open(self._resolve_file(name), "r", encoding="utf-8") as file:
            option_list = json.load(file)

            return [
                vo.Option(
                    value=option["value"],
                    label=option["label"],
                    icon=option.get("icon", None),
                )
                for option in option_list
            ]

    def list_countries(self) -> list[vo.Option]:
        return self._read_options_from_file("countries.json")

    def list_contact_types(self) -> list[vo.Option]:
        return self._read_options_from_file("contact_types.json")

    def list_genres(self) -> list[vo.Option]:
        return self._read_options_from_file("genres.json")

    def list_nationality_types(self) -> list[vo.Option]:
        return self._read_options_from_file("nationality_types.json")

    def list_relationship_types(self) -> list[vo.Option]:
        return self._read_options_from_file("contact_relationship_types.json")

    def list_sex(self) -> list[vo.Option]:
        return self._read_options_from_file("sex.json")
