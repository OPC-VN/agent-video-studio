"""Presets chosen from the TK3 measurements on a 12 GB GPU / 64 GB RAM machine (BENCH.md 2026-11-28)."""
from video_studio.contract import ContractError

DEFAULT = "final"
BASE_STEPS = 8
REFINE_STEPS = 3
SOURCE = "BENCH.md 2026-11-28"
NEW_PROMPT_EXTRA_SECONDS = 75

# upscale_factor: what the engine uses; upscale_arg: passed as --upscale-factor only when not the default
PRESETS = {
    "draft": {"width": 960, "height": 544, "min": 4, "max": 5, "default": 5,
              "upscale_factor": 2, "upscale_arg": None, "expected_seconds": 441},
    "final": {"width": 1344, "height": 768, "min": 4, "max": 8, "default": 8,
              "upscale_factor": 2, "upscale_arg": None, "expected_seconds": 480},
    "quality": {"width": 1344, "height": 768, "min": 4, "max": 8, "default": 8,
                "upscale_factor": 1.5, "upscale_arg": "1.5", "expected_seconds": 541},
}


def resolve(preset, seconds) -> dict:
    """Validated preset plus the clip length (the preset default when `seconds` is None)."""
    name = DEFAULT if preset is None else preset
    spec = PRESETS.get(name) if isinstance(name, str) else None
    if spec is None:
        raise ContractError(f"Unknown preset {name!r}; choose one of: {', '.join(PRESETS)}.")
    value = spec["default"] if seconds is None else seconds
    if isinstance(value, bool) or not isinstance(value, int) or not spec["min"] <= value <= spec["max"]:
        raise ContractError(f"Preset {name} takes --seconds from {spec['min']} to {spec['max']}.")
    return {**spec, "name": name, "seconds": value}
