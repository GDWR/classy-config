from logging import getLogger
from pathlib import Path
from typing import Any, Callable, Dict, List, MutableMapping, Optional, Type, TypeVar, Union, cast, get_origin

from pydantic import BaseModel

from ._util import merge_dicts
from .loader import Loader, auto_loader

logger = getLogger(__name__)

_config: dict[str, Any] = {}


def register_config(
    filepath: Union[str, Path],
    prefix: Optional[str] = None,
    loader: Loader = auto_loader,
    strict: bool = False
) -> None:
    """
    Register a config file to load from.

    :param filepath: Path to the config to load.
    :param prefix: Prefix all config values loaded.
    :param loader: Loader to user for gathering values from config file.
        The default `auto_loader` will resolve a loader from the config file's extension.
    :param strict: If strict, any duplicate keys will raise a ValueError.
        If not strict, duplicate keys will attempt to be merged if both values are dicts.
    :return:
    """
    if isinstance(filepath, str):
        filepath = Path(filepath)

    if not filepath.match("*.env") and not filepath.exists():
        raise FileNotFoundError(filepath)

    raw_config = loader(filepath)

    if prefix:
        raw_config = {prefix: raw_config}

    for key, val in raw_config.items():
        current_value = _config.get(key)

        if current_value is None:
            _config[key] = val
            continue

        if strict:
            raise ValueError("Conflicting config")

        logger.warning("Conflicting config value, merging")

        if not isinstance(current_value, dict):
            logger.warning("Dropping conflicting config value. [%s:%s]", key, val)
            continue

        _config[key] = merge_dicts(current_value, val)


def get_raw_config() -> MutableMapping[str, Any]:
    """:return: The current loaded config."""
    return _config.copy()


T = TypeVar("T")


class _ResolveFromConfig(type):
    def __call__(cls, variable_path: str, type_: Callable[..., T], deliminator: str = ".") -> T:

        config_value_path = variable_path.split(deliminator)

        data = _config

        for step in config_value_path:
            try:
                data = data[step]
            except KeyError:
                # Keep exact matches backward compatible. Case-insensitive
                # matches are used only when they identify a unique key.
                matches = [
                    key for key in data
                    if isinstance(key, str) and key.casefold() == step.casefold()
                ]
                if not matches:
                    raise KeyError(f"Config: {variable_path} does not exist") from None
                if len(matches) > 1:
                    raise KeyError(f"Config: {variable_path} is ambiguous; use exact case") from None
                data = data[matches[0]]

        if get_origin(cast(Type, type_)) in (List, Dict):
            return type_(data)
        if issubclass(cast(Type, type_), BaseModel):
            return type_(**data)
        else:
            return type_(data)


class ConfigValue(metaclass=_ResolveFromConfig):
    """Resolve to a value defined within the config."""
