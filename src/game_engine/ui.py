from collections.abc import Iterable
import os
import re
import sys
import textwrap

from rich.console import Console

from .config import EngineConfig
from .layout import validate_text_block

_STYLE_MAP = {
    "title": "bold cyan",
    "text": "white",
    "menu": "green",
    "menu_new": "bold yellow",
    "prompt": "yellow",
    "error": "bold red",
}

DEFAULT_CONSOLE = Console()
_RICH_TAG_RE = re.compile(r"\[/?[^\]]+\]")

try:
    import msvcrt
except ImportError:
    msvcrt = None


def _console_for(config: EngineConfig, console: Console | None) -> Console:
    if console is not None:
        return console
    return Console(no_color=not config.use_color)


def _use_single_key_input(input_func) -> bool:
    is_frozen = bool(getattr(sys, "frozen", False))
    return msvcrt is not None and input_func is input and (sys.stdin.isatty() or is_frozen)


def _is_escape_key(value: str) -> bool:
    return value in {"\x1b", "^[", "esc", "ESC"}


def _read_single_key() -> str:
    key = msvcrt.getwch()
    if key == "\x03":
        raise KeyboardInterrupt()
    return key


def _can_clear_screen(input_func) -> bool:
    if input_func is not input:
        return False
    if _use_single_key_input(input_func):
        return True
    return sys.stdin.isatty() or sys.stdout.isatty()


def clear_screen() -> None:
    command = "cls" if sys.platform.startswith("win") else "clear"
    result = os.system(command)
    if result != 0:
        print("\033[2J\033[H", end="")


def display_text(
    text: str,
    config: EngineConfig,
    *,
    style: str = "text",
    console: Console | None = None,
) -> None:
    render_text = text
    if style == "title":
        render_text = text + "\n"
    if config.strict_overflow:
        plain_text = _RICH_TAG_RE.sub("", render_text)
        validate_text_block(plain_text, config)
    active_console = _console_for(config, console)
    active_console.print(render_text, style=_STYLE_MAP.get(style, "white"))


def build_numbered_menu(options: list[str]) -> dict[str, int]:
    if not options:
        raise ValueError("Menu requires at least one option")
    if len(options) > 10:
        raise ValueError("Menu supports up to 10 options (1-0)")

    keys = [str(i) for i in range(1, 10)] + ["0"]
    return {keys[index]: index for index in range(len(options))}


def render_menu(
    options: list[str],
    config: EngineConfig,
    *,
    console: Console | None = None,
) -> dict[str, int]:
    mapping = build_numbered_menu(options)
    lines = [f"{key}) {options[index]}" for key, index in mapping.items()]
    block = "\n" + "\n".join(lines)

    if config.strict_overflow:
        validate_text_block(block, config)

    active_console = _console_for(config, console)
    active_console.print("")
    for line in lines:
        active_console.print(line, style=_STYLE_MAP["menu"])

    return mapping


def render_menu_two_columns(
    options: list[str],
    config: EngineConfig,
    *,
    console: Console | None = None,
    gap: int = 4,
) -> dict[str, int]:
    mapping = build_numbered_menu(options)
    entries = [f"{key}) {options[index]}" for key, index in mapping.items()]
    split_index = (len(entries) + 1) // 2
    left_column_entries = entries[:split_index]
    right_column_entries = entries[split_index:]
    column_width = max(len(entry) for entry in left_column_entries)

    lines: list[str] = []
    for index, left in enumerate(left_column_entries):
        if index < len(right_column_entries):
            right = right_column_entries[index]
            line = f"{left:<{column_width}}{' ' * gap}{right}"
        else:
            line = left
        lines.append(line)

    block = "\n" + "\n".join(lines)
    if config.strict_overflow:
        validate_text_block(block, config)

    active_console = _console_for(config, console)
    active_console.print("")
    for line in lines:
        active_console.print(line, style=_STYLE_MAP["menu"])

    return mapping


def prompt_choice(
    valid_choices: Iterable[str],
    config: EngineConfig,
    *,
    prompt: str = "",
    console: Console | None = None,
    input_func=input,
    clear_on_valid: bool = True,
    esc_choice: str | None = None,
) -> str:
    valid_set = set(valid_choices)

    while True:
        if _use_single_key_input(input_func):
            choice = _read_single_key().strip()
        else:
            choice = input_func(prompt).strip()

        if _is_escape_key(choice) and esc_choice in valid_set:
            if clear_on_valid and _can_clear_screen(input_func):
                clear_screen()
            return esc_choice

        if choice in valid_set:
            if clear_on_valid and _can_clear_screen(input_func):
                clear_screen()
            return choice


def wait_for_enter(
    config: EngineConfig,
    *,
    message: str = "Press any key to continue...",
    console: Console | None = None,
    input_func=input,
    clear_on_continue: bool = True,
) -> None:
    if config.strict_overflow:
        validate_text_block(message, config)
    active_console = _console_for(config, console)
    active_console.print("")
    active_console.print(message, style=_STYLE_MAP["prompt"], end="")
    if _use_single_key_input(input_func):
        _read_single_key()
        active_console.print("")
    else:
        input_func()

    if clear_on_continue and _can_clear_screen(input_func):
        clear_screen()


def display_longform_text(
    paragraphs: list[str],
    config: EngineConfig,
    *,
    title: str | None = None,
    console: Console | None = None,
    input_func=input,
) -> None:
    width = max(20, int(config.screen.width) - 2)
    page_height = max(4, int(config.screen.height) - 4)
    wrapped_lines: list[str] = []

    if title:
        wrapped_lines.extend(textwrap.wrap(title, width=width) or [title])
        wrapped_lines.append("")

    for paragraph in paragraphs:
        if not paragraph:
            wrapped_lines.append("")
            continue
        wrapped_lines.extend(textwrap.wrap(paragraph, width=width))
        wrapped_lines.append("")

    if wrapped_lines and wrapped_lines[-1] == "":
        wrapped_lines.pop()

    if not wrapped_lines:
        return

    pages = [wrapped_lines[index : index + page_height] for index in range(0, len(wrapped_lines), page_height)]
    for index, page in enumerate(pages, start=1):
        if _can_clear_screen(input_func):
            clear_screen()
        display_text("\n".join(page), config, style="text", console=console)
        if index < len(pages):
            wait_for_enter(
                config,
                message="\nPress any key for more...",
                console=console,
                input_func=input_func,
                clear_on_continue=True,
            )


def prompt_amount(
    max_amount: int,
    *,
    prompt: str = "Amount: ",
    input_func=input,
) -> int | None:
    if _use_single_key_input(input_func):
        buffer = ""
        print(prompt, end="", flush=True)
        while True:
            key = _read_single_key()
            if _is_escape_key(key):
                print("")
                if _can_clear_screen(input_func):
                    clear_screen()
                return None
            if key in {"\r", "\n"}:
                print("")
                if not buffer:
                    continue
                if not buffer.isdigit():
                    buffer = ""
                    print(prompt, end="", flush=True)
                    continue
                value = int(buffer)
                if value == 0:
                    if _can_clear_screen(input_func):
                        clear_screen()
                    return None
                if 1 <= value <= max_amount:
                    if _can_clear_screen(input_func):
                        clear_screen()
                    return value
                buffer = ""
                print(prompt, end="", flush=True)
                continue
            if key == "\x08":
                if buffer:
                    buffer = buffer[:-1]
                    print("\b \b", end="", flush=True)
                continue
            if key.isdigit():
                buffer += key
                print(key, end="", flush=True)
        
    while True:
        raw = input_func(prompt).strip()
        if _is_escape_key(raw):
            if _can_clear_screen(input_func):
                clear_screen()
            return None
        if not raw.isdigit():
            continue
        value = int(raw)
        if value == 0:
            if _can_clear_screen(input_func):
                clear_screen()
            return None
        if 1 <= value <= max_amount:
            if _can_clear_screen(input_func):
                clear_screen()
            return value
