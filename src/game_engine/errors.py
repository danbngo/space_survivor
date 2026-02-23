class ScreenOverflowError(RuntimeError):
    def __init__(self, message: str, *, width: int, height: int) -> None:
        self.width = width
        self.height = height
        super().__init__(message)
