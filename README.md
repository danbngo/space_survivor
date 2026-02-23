# Space Survivor Text Adventure Engine

A small Python text adventure engine for an encounter-driven space survival campaign.

## Features

- Colorized terminal text using `rich`
- Numbered menus using keys `1-0` (up to 10 choices)
- Save/load system with title options: New Game / Continue
- Encounter-driven campaign loop with unlock requirements and branching outcomes
- Gradual stat reveal system (incremental-style progression)
- Longform paginated text rendering (prevents text clipping)
- Configurable virtual screen dimensions with strict overflow detection

## Quick Start

```bash
python -m pip install -e .[dev]
python -m game_engine
```

Or run the helper script:

```bash
./run_game.sh
```

## Build a Windows Executable

Create a standalone executable (players do not need Python installed):

```bat
build_release.bat
```

Output file:

- `dist/DungeonCrawler.exe`

## Auto-Rebuild for Playtesting

To automatically rebuild the executable whenever source files change:

```bat
watch_release.bat
```

This watcher monitors `src/`, `tests/`, and `pyproject.toml`, then reruns PyInstaller after every save.

## Current Gameplay Loop

- Title screen: choose `New Game`, `Continue`, or `Quit`.
- New game: intro -> captain name -> ship name -> save slot.
- Main loop: scan sector (encounter), dock/sell cargo, save, or return to title.
- Encounters unlock and branch based on state and previous outcomes.
- Visible stats expand over time as systems become known.

## Save Data

- Save files live under `saves/`.
- The game autosaves after actions and on quit-to-title.

## Encounter Authoring

- Encounter files live in `src/game_engine/encounters/`.
- Add one file per encounter with availability requirements, choices, text, and outcomes.
- Register new encounters in `src/game_engine/encounters/registry.py`.

## Screen Rules

- Default virtual screen size: `80x24`
- If a line exceeds the configured width, render fails.
- If total rendered lines exceed configured height, render fails.

Adjust settings in `src/game_engine/config.py`.
