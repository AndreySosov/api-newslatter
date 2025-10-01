from src.application.dto.regular_letter import CreateLetterDTO
from src.application.interactors.create_regular_letter_interactor import CreateRegularLetterInteractor

import pytest
from src.application.interactors.remove_from_scheduling_interactor import RemoveFromSchedulingInteractor
import random


@pytest.mark.asyncio
async def test_update_if_exists(logger, config, transaction_manager, letters_mapper, session, redis_source):
    client_id = random.randint(1, 100)
    dto = CreateLetterDTO(
        client_id=client_id, email="email", liable_manager_name="liable_manager_name",
        liable_manager_email="liable_manager_email", time_interval="12h", enabled=1,
    )
    interactor1 = CreateRegularLetterInteractor(
        logger=logger, transaction_manager=transaction_manager,
        letters_mapper=letters_mapper, redis_source=redis_source
    )
    first = await interactor1(dto)
    taskid_one = first.task_id
    logger.info(taskid_one)

    interactor2 = RemoveFromSchedulingInteractor(
        transaction_manager=transaction_manager, logger=logger,
        redis_source=redis_source, letters_mapper=letters_mapper,
    )
    await interactor2(client_id=client_id)
    assert interactor1.redis_source is interactor2.redis_source
    all_scheduled = await redis_source.get_schedules()
    assert not any([obj.schedule_id == taskid_one for obj in all_scheduled])

    interactor = CreateRegularLetterInteractor(
        logger=logger, transaction_manager=transaction_manager,
        letters_mapper=letters_mapper, redis_source=redis_source
    )
    second = await interactor(dto)
    taskid_two = second.task_id
    assert taskid_one != taskid_two
