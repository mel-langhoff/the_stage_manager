import pytest

from the_stage_manager.profiles import get_profile


def test_training_profile():
    profile = get_profile("training")

    assert profile.allow_training
    assert not profile.allow_chat
    assert not profile.allow_generation


def test_inference_profile():
    profile = get_profile("inference")

    assert profile.allow_generation
    assert not profile.allow_training


def test_development_profile():
    profile = get_profile("development")

    assert profile.allow_chat


def test_unknown_profile():
    with pytest.raises(ValueError):
        get_profile("potato")