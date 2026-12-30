from typing import Callable
from dataclasses import dataclass

@dataclass
class AuthenticationCommand:
    user_id: str
    username: str
    password: str
    password_matches: bool
    token_generator: Callable[[str, list[str]], str]