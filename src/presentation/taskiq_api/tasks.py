from src.presentation.taskiq_api.main import broker


@broker.task
async def execute_regular_task():
    return
