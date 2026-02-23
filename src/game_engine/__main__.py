from datetime import datetime
from pathlib import Path
import platform
import sys
import traceback

try:
    from .main import run
except ImportError:
    from game_engine.main import run


def write_crash_log(error: BaseException) -> None:
    log_path = Path.cwd() / "space_survivor_error_log.txt"
    timestamp = datetime.now().isoformat(timespec="seconds")
    lines = [
        "=" * 72,
        f"Timestamp: {timestamp}",
        f"Platform: {platform.platform()}",
        f"Python: {platform.python_version()}",
        f"Error: {type(error).__name__}: {error}",
        "",
        "Traceback:",
        traceback.format_exc(),
        "",
    ]
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def is_frozen_windows_exe() -> bool:
    return bool(getattr(sys, "frozen", False)) and sys.platform.startswith("win")


def wait_before_close() -> None:
    print("Press any key to close...")
    try:
        import msvcrt

        msvcrt.getwch()
    except Exception:
        input()


if __name__ == "__main__":
    exit_code = 0
    try:
        run()
    except KeyboardInterrupt:
        exit_code = 130
        print("Interrupted.")
    except BaseException as error:
        write_crash_log(error)
        print("A fatal error occurred. See space_survivor_error_log.txt for details.")
        traceback.print_exc()
        exit_code = 1
    finally:
        if is_frozen_windows_exe():
            wait_before_close()

    raise SystemExit(exit_code)
