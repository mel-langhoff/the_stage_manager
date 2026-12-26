import pytest

from the_stage_manager.scheduler import Scheduler


def test_single_active_job():
    scheduler = Scheduler("inference")

    chat = scheduler.submit("Director", "chat")
    generation = scheduler.submit("Backstage", "generation")

    assert scheduler.start_next() == chat
    assert scheduler.start_next() is None

    scheduler.finish(chat.id)

    assert scheduler.start_next() == generation


def test_training_profile_blocks_chat():
    scheduler = Scheduler("training")

    with pytest.raises(ValueError):
        scheduler.submit("Director", "chat")


def test_training_profile_accepts_training():
    scheduler = Scheduler("training")

    job = scheduler.submit("Night School", "training")

    assert scheduler.start_next() == job


def test_empty_queue():
    scheduler = Scheduler()

    assert scheduler.start_next() is None


def test_wrong_job_cannot_finish():
    scheduler = Scheduler()

    scheduler.submit("Director", "chat")
    scheduler.start_next()

    with pytest.raises(ValueError):
        scheduler.finish("wrong-id")