"""Test the methods and classes in the scheduler module."""

import asyncio

from alder.persistence import Persistence
from alder.persistence.memory import InMemoryDocumentClient
from alder.scheduler.scheduler import Scheduler
from alder.settings import AppSettings


def test_run_once() -> None:
    """A single evaluation cycle completes."""

    async def evaluate() -> None:
        scheduler = Scheduler(
            settings=AppSettings(),
            db=Persistence(InMemoryDocumentClient()),
        )

        await asyncio.wait_for(
            scheduler.run_once(),
            timeout=1,
        )

    asyncio.run(evaluate())


def test_scheduler_lifecycle() -> None:
    """The scheduler runs until shutdown is requested."""

    async def evaluate() -> None:
        scheduler = Scheduler(
            settings=AppSettings(),
            db=Persistence(InMemoryDocumentClient()),
        )
        task = asyncio.create_task(scheduler.run())

        try:
            # Yield control to allow the scheduler to start.
            await asyncio.sleep(0)

            assert not task.done()

        finally:
            scheduler.stop()

            await asyncio.wait_for(task, timeout=1)

        assert task.done()
        assert not task.cancelled()

    asyncio.run(evaluate())
