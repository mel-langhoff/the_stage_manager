from unittest.mock import Mock

import pytest

from the_stage_manager.controller import StageManager


def test_chat_preparation():
    coordinator = Mock()
    manager = StageManager("inference", coordinator)

    job = manager.submit("Director", "chat")

    assert manager.start_next() == job
    coordinator.before_chat.assert_called_once()


def test_generation_preparation():
    coordinator = Mock()
    coordinator.comfy_idle.return_value = True

    manager = StageManager("inference", coordinator)
    job = manager.submit("Backstage", "generation")

    assert manager.start_next() == job
    coordinator.before_flux.assert_called_once()


def test_failed_preparation():
    coordinator = Mock()
    coordinator.before_chat.side_effect = RuntimeError(
        "ComfyUI busy"
    )

    manager = StageManager("inference", coordinator)
    manager.submit("Director", "chat")

    with pytest.raises(RuntimeError):
        manager.start_next()

    assert manager.status()["active"] is None