from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CreateLetterDTO:
    email: str
    time_interval: str
