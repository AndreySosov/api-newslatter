from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CreateLetterDTO:
    client_id: int
    email: str
    liable_manager_name: str | None
    liable_manager_email: str | None
    time_interval: str
    enabled: int
