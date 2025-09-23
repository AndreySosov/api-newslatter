import structlog
from fastapi import APIRouter, HTTPException
from dishka.integrations.fastapi import inject
from dishka import FromDishka
from src.application.dto.regular_letter import CreateLetterDTO
from src.application.interactors.create_regular_letter_interactor import CreateRegularLetterInteractor
from fastapi.responses import JSONResponse
from src.infrastructure.reader.letters_reader import LettersReader, Letter
from src.infrastructure.exceptions import ObjDoesNotExistsError

router = APIRouter(
    prefix="/api/newsletter",
    tags=["Relate to /api/newsletter"],
)


@router.post("/")
@inject
async def add_new_letter_to_cron(
        payload: CreateLetterDTO, interactor: FromDishka[CreateRegularLetterInteractor],
        logger: FromDishka[structlog.BoundLogger]
):
    try:
        await interactor(payload)
        return JSONResponse({"status": "done", "msg": "created_successfully"}, status_code=200)
    except Exception as e:
        logger.exception(str(e))
        raise HTTPException(status_code=400, detail=f"Error {str(e)}")


@router.get("/all/")
@inject
async def get_all_scheduled_letters(
        reader: FromDishka[LettersReader]
) -> list[Letter]:
    return await reader.get_all_letters()


@router.get("/{email}/")
@inject
async def get_all_scheduled_letter_by_email(email: str, reader: FromDishka[LettersReader]):
    try:
        return await reader.get_letter_by_email(email=email)
    except ObjDoesNotExistsError:
        raise HTTPException(status_code=400, detail="does not exist")
