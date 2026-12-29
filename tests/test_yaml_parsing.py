from pathlib import Path

import pytest

from classy_config import ConfigValue, register_config


@pytest.mark.parametrize("suffix", [".yaml", ".yml"])
def test_yaml_config(tmp_path: Path, suffix: str):
    filepath = tmp_path / f"config{suffix}"
    filepath.write_text(
        "app:\n  name: Example\n  port: 8080\n  debug: true\n  size: 2.5\n"
        "  message: Héllo\n  hosts: [localhost, test]\n",
        encoding="utf-8",
    )
    prefix = f"yaml-{suffix[1:]}"
    register_config(filepath=str(filepath) if suffix == ".yml" else filepath, prefix=prefix)

    assert ConfigValue(f"{prefix}.app.name", str) == "Example"
    assert ConfigValue(f"{prefix}.app.port", int) == 8080
    assert ConfigValue(f"{prefix}.app.debug", bool) is True
    assert ConfigValue(f"{prefix}.app.size", float) == 2.5
    assert ConfigValue(f"{prefix}.app.message", str) == "Héllo"
    assert ConfigValue(f"{prefix}.app.hosts", list) == ["localhost", "test"]


@pytest.mark.parametrize("contents", ["", "null", "- item", "42", "1: value"])
def test_yaml_config_requires_a_string_keyed_mapping(tmp_path: Path, contents: str):
    filepath = tmp_path / "invalid.yaml"
    filepath.write_text(contents, encoding="utf-8")

    with pytest.raises(ValueError, match="YAML config must be a mapping with string keys"):
        register_config(filepath=filepath, prefix="invalid-yaml")
