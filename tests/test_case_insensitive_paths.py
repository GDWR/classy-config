from pathlib import Path

import pytest

from classy_config import ConfigValue, register_config


def test_case_insensitive_env_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env_path = tmp_path / "config.env"
    env_path.write_text("")
    monkeypatch.setenv("CLASSY_TEST_UPPER", "31")
    register_config(env_path, prefix="CaseEnv")

    assert ConfigValue("caseenv.classy_test_upper", int) == 31
    assert ConfigValue("CASEENV->CLASSY_TEST_UPPER", int, deliminator="->") == 31


def test_case_insensitive_nested_path(tmp_path: Path) -> None:
    config_path = tmp_path / "config.json"
    config_path.write_text('{"Nested": {"VALUE": 42}}')
    register_config(config_path, prefix="CaseJson")

    assert ConfigValue("casejson.nEsTeD.value", int) == 42


def test_case_insensitive_path_collision(tmp_path: Path) -> None:
    config_path = tmp_path / "config.json"
    config_path.write_text('{"Name": "first", "NAME": "second"}')
    register_config(config_path, prefix="CaseConflict")

    # Exact matches still access both distinguishable keys.
    assert ConfigValue("CaseConflict.Name", str) == "first"
    assert ConfigValue("CaseConflict.NAME", str) == "second"
    with pytest.raises(KeyError, match="ambiguous"):
        ConfigValue("CaseConflict.name", str)


def test_case_insensitive_missing_key(tmp_path: Path) -> None:
    config_path = tmp_path / "config.json"
    config_path.write_text('{"Existing": 1}')
    register_config(config_path, prefix="CaseMissing")

    with pytest.raises(KeyError, match="CaseMissing.Absent does not exist"):
        ConfigValue("CaseMissing.Absent", int)
