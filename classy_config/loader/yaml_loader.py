from pathlib import Path
from typing import Any, MutableMapping

import yaml


def yaml_loader(filepath: Path) -> MutableMapping[str, Any]:
    """Open and load a config mapping from a YAML file."""
    with filepath.open("r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    if not isinstance(config, dict) or not all(isinstance(key, str) for key in config):
        raise ValueError("YAML config must be a mapping with string keys")

    return config
