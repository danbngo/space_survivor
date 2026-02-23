"""Text adventure game engine package."""

from .config import EngineConfig, ScreenConfig
from .errors import ScreenOverflowError

__all__ = ["EngineConfig", "ScreenConfig", "ScreenOverflowError"]
