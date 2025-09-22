from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RegularLetter:
    email: str
    time_interval: str
    task_id: str
