from io import StringIO

import pytest
from rich.console import Console

from game_engine.config import EngineConfig, ScreenConfig
from game_engine.errors import ScreenOverflowError
from game_engine.ui import build_numbered_menu, prompt_choice, render_menu


def make_console() -> tuple[Console, StringIO]:
    buffer = StringIO()
    console = Console(file=buffer, force_terminal=False, color_system=None)
    return console, buffer


def test_build_numbered_menu_maps_10th_choice_to_zero() -> None:
    options = [f"Option {i}" for i in range(1, 11)]
    mapping = build_numbered_menu(options)

    assert mapping["1"] == 0
    assert mapping["9"] == 8
    assert mapping["0"] == 9


def test_build_numbered_menu_raises_for_more_than_10() -> None:
    options = [str(i) for i in range(11)]

    with pytest.raises(ValueError):
        build_numbered_menu(options)


def test_render_menu_raises_on_overflow() -> None:
    config = EngineConfig(screen=ScreenConfig(width=8, height=10), strict_overflow=True)
    console, _ = make_console()

    with pytest.raises(ScreenOverflowError):
        render_menu(["very-long-option"], config, console=console)


def test_prompt_choice_retries_until_valid() -> None:
    config = EngineConfig()
    console, buffer = make_console()

    entries = iter(["x", "2"])

    def fake_input(_: str) -> str:
        return next(entries)

    choice = prompt_choice(["1", "2"], config, console=console, input_func=fake_input)

    assert choice == "2"
    assert buffer.getvalue() == ""


def test_prompt_choice_escape_maps_to_back_choice() -> None:
    config = EngineConfig()
    console, _ = make_console()

    entries = iter(["\x1b"])

    def fake_input(_: str) -> str:
        return next(entries)

    choice = prompt_choice(
        ["1", "2", "3"],
        config,
        console=console,
        input_func=fake_input,
        esc_choice="3",
    )

    assert choice == "3"
