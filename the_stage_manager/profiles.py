from dataclasses import dataclass


@dataclass(frozen=True)
class Profile:
    name: str
    description: str
    reserve_ram_gb: float
    reserve_vram_mb: int
    allow_chat: bool
    allow_generation: bool
    allow_training: bool


PROFILES = {
    "desktop": Profile(
        "Desktop",
        "Normal everyday computer use",
        2, 0, True, False, False,
    ),

    "development": Profile(
        "Development",
        "Coding and testing applications",
        3, 0, True, False, False,
    ),

    "inference": Profile(
        "Inference",
        "Generating AI artwork",
        2, 4500, True, True, False,
    ),

    "training": Profile(
        "Training",
        "Dedicated AI model training",
        2, 5000, False, False, True,
    ),
}


def get_profile(name):
    if name not in PROFILES:
        raise ValueError(f"Unknown profile: {name}")

    return PROFILES[name]