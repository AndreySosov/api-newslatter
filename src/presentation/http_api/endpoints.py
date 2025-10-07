import structlog
from dishka import FromDishka
from dishka.integrations.fastapi import inject
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from src.application.dto.regular_letter import CreateLetterDTO
from src.application.interactors.create_regular_letter_interactor import CreateRegularLetterInteractor
from src.application.interactors.remove_from_scheduling_interactor import RemoveFromSchedulingInteractor
from src.infrastructure.exceptions import ObjDoesNotExistsError
from src.infrastructure.reader.letters_reader import Letter, LettersReader
from src.presentation.taskiq_api.main import broker
from src.presentation.taskiq_api.tasks import execute_regular_task


health_router = APIRouter(prefix="", tags=["health"])
router = APIRouter(
    prefix="/api/newsletter",
    tags=["Relate to /api/newsletter"],
)


@health_router.get("/health/")
async def health_check() -> JSONResponse:
    return JSONResponse({"status": "ok"}, status_code=200)


@router.post("/")
@inject
async def add_new_letter_to_cron(
        payload: CreateLetterDTO, interactor: FromDishka[CreateRegularLetterInteractor],
        logger: FromDishka[structlog.BoundLogger]
) -> JSONResponse:
    try:
        await interactor(payload)
        return JSONResponse({"status": "done", "msg": "created_successfully"}, status_code=200)
    except Exception:
        logger.exception("smth went wrong")
        raise HTTPException(status_code=400, detail="Server error")


@router.get("/all/")
@inject
async def get_all_scheduled_letters(
        reader: FromDishka[LettersReader]
) -> list[Letter]:
    return await reader.get_all_letters()


@router.get("/{client_id}/")
@inject
async def get_all_scheduled_letter_by_client_id(client_id: int, reader: FromDishka[LettersReader]) -> Letter:
    try:
        return await reader.get_letter_by_client_id(client_id=client_id)
    except ObjDoesNotExistsError:
        raise HTTPException(status_code=404, detail="does not exist")


@router.delete("/{client_id}/")
@inject
async def remove_from_scheduling(
        client_id: int, interactor: FromDishka[RemoveFromSchedulingInteractor],
        logger: FromDishka[structlog.BoundLogger]
) -> JSONResponse:
    try:
        await interactor(client_id=client_id)
        return JSONResponse({"status": "done"}, status_code=200)
    except ObjDoesNotExistsError:
        raise HTTPException(status_code=400, detail="does not exist")
    except Exception:
        logger.exception("smth went wrong")
        raise HTTPException(status_code=400, detail="Server error")


@health_router.post("/test/")
@inject
async def takiqkick() -> JSONResponse:
    await broker.startup()
    await execute_regular_task.kiq(
        client_email="vanogalen@yandex.ru",
        liable_manager_name="name",
        liable_manager_email="test@t.com"
    )
    return JSONResponse({"status": "done"}, status_code=200)
