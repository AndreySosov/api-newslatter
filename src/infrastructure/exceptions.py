from enum import Enum


class ErrorMessage(Enum):
    obj_does_not_exist = "Scheduled letter with email=%s does not exist"

    def format(self, *args) -> str:
        return self.value % args


class ObjDoesNotExistsError(Exception):
    pass


class TransactionError(Exception):
    pass
