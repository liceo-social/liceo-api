from dataclasses import dataclass


@dataclass(frozen=True)
class BaseResult:
    success: bool
    error: str | None = None
