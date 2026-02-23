from .config import EngineConfig
from .errors import ScreenOverflowError


def _split_lines(text: str) -> list[str]:
    lines = text.splitlines()
    return lines if lines else [""]


def validate_text_block(text: str, config: EngineConfig) -> None:
    lines = _split_lines(text)
    screen_width = config.screen.width
    screen_height = config.screen.height

    for line in lines:
        if len(line) > screen_width:
            raise ScreenOverflowError(
                f"Text width overflow: line length {len(line)} exceeds screen width {screen_width}",
                width=screen_width,
                height=screen_height,
            )

    if len(lines) > screen_height:
        raise ScreenOverflowError(
            f"Text height overflow: {len(lines)} lines exceed screen height {screen_height}",
            width=screen_width,
            height=screen_height,
        )
