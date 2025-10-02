from dataclasses import dataclass


@dataclass
class ClientInfoDto:
    client_email: str
    liable_manager_name: str | None
    liable_manager_email: str | None
