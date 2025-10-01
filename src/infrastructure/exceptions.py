from enum import Enum
from typing import Any


class ErrorMessage(Enum):
    obj_does_not_exist = "Scheduled letter with client_id={client_id} does not exist"
    wrong_cron_format = "Wrong time interval format, you can use weeks/days/hours"

    def format(self, **kwargs: Any) -> str:
        return self.value.format(**kwargs)


class ObjDoesNotExistsError(Exception):
    pass


class TransactionError(Exception):
    pass


class CronFormatError(Exception):
    pass
