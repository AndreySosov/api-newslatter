from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RegularLetter:
    email: str
    liable_manager_name: str
    liable_manager_email: str
    time_interval: str
    task_id: str
