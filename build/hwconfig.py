"""Load config/world.yaml, with config/world.local.yaml (gitignored) merged on top."""

from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
CONFIG_DIR = REPO / "config"


def _merge(base: dict, override: dict) -> dict:
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _merge(base[key], value)
        else:
            base[key] = value
    return base


def load() -> dict:
    with open(CONFIG_DIR / "world.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    local = CONFIG_DIR / "world.local.yaml"
    if local.exists():
        with open(local, encoding="utf-8") as f:
            _merge(cfg, yaml.safe_load(f) or {})
    return cfg
