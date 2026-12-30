from dataclasses import dataclass


@dataclass
class Option:
    value: str
    label: str
    icon: str | None
