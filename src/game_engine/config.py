from dataclasses import dataclass, field


@dataclass(slots=True)
class ScreenConfig:
    width: int = 80
    height: int = 24


@dataclass(slots=True)
class EngineConfig:
    screen: ScreenConfig = field(default_factory=ScreenConfig)
    use_color: bool = True
    strict_overflow: bool = True
