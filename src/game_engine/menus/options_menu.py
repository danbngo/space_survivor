from ..config import EngineConfig
from ..ui import display_text, prompt_choice, render_menu


def options_menu(config: EngineConfig) -> str:
    display_text("Options", config, style="title")
    options = ["Save Game", "Quit to Title", "Back"]
    mapping = render_menu(options, config)
    back_key = next(key for key, index in mapping.items() if options[index] == "Back")
    return options[
        mapping[
            prompt_choice(
                mapping.keys(),
                config,
                esc_choice=back_key,
            )
        ]
    ]
