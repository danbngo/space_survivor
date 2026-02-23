import pytest

from game_engine.config import EngineConfig, ScreenConfig
from game_engine.errors import ScreenOverflowError
from game_engine.layout import validate_text_block


def test_validate_text_block_allows_fitting_text() -> None:
    config = EngineConfig(screen=ScreenConfig(width=20, height=3))
    validate_text_block("hello\nworld", config)


def test_validate_text_block_raises_on_width_overflow() -> None:
    config = EngineConfig(screen=ScreenConfig(width=5, height=10))

    with pytest.raises(ScreenOverflowError):
        validate_text_block("this line is too long", config)


def test_validate_text_block_raises_on_height_overflow() -> None:
    config = EngineConfig(screen=ScreenConfig(width=50, height=2))

    with pytest.raises(ScreenOverflowError):
        validate_text_block("a\nb\nc", config)
