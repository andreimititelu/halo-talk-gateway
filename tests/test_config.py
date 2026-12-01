from pathlib import Path

import pytest

from halotalk_gateway.config import ConfigError, load_settings

FILE_SECRET = "postgresql+psycopg://gateway:file-pass-7Qx@db.internal/halotalk"  # noqa: S105
ENV_SECRET = "postgresql+psycopg://gateway:env-pass-9Zk@db.internal/halotalk"  # noqa: S105


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("HALOTALK_CONFIG", "HALOTALK_DATABASE__URL", "HALOTALK_LOG_LEVEL"):
        monkeypatch.delenv(name, raising=False)


def write_config(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "halotalk.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_defaults_when_nothing_is_configured() -> None:
    settings = load_settings()
    assert settings.log_level == "INFO"
    assert settings.database is None


def test_loads_from_file(tmp_path: Path) -> None:
    path = write_config(tmp_path, f"log_level: DEBUG\ndatabase:\n  url: {FILE_SECRET}\n")
    settings = load_settings(path)
    assert settings.log_level == "DEBUG"
    assert settings.database is not None
    assert settings.database.url.get_secret_value() == FILE_SECRET


def test_file_can_be_named_in_the_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = write_config(tmp_path, "log_level: WARNING\n")
    monkeypatch.setenv("HALOTALK_CONFIG", str(path))
    assert load_settings().log_level == "WARNING"


def test_environment_overrides_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = write_config(tmp_path, f"log_level: DEBUG\ndatabase:\n  url: {FILE_SECRET}\n")
    monkeypatch.setenv("HALOTALK_DATABASE__URL", ENV_SECRET)
    settings = load_settings(path)
    assert settings.log_level == "DEBUG"
    assert settings.database is not None
    assert settings.database.url.get_secret_value() == ENV_SECRET


def test_missing_file_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="not found"):
        load_settings(tmp_path / "absent.yaml")


def test_unknown_setting_is_rejected(tmp_path: Path) -> None:
    path = write_config(tmp_path, "log_levle: DEBUG\n")
    with pytest.raises(ValueError, match="log_levle"):
        load_settings(path)


@pytest.mark.parametrize("source", ["file", "environment"])
def test_printed_configuration_shows_no_secret_values(
    source: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    if source == "file":
        secret = FILE_SECRET
        settings = load_settings(write_config(tmp_path, f"database:\n  url: {secret}\n"))
    else:
        secret = ENV_SECRET
        monkeypatch.setenv("HALOTALK_DATABASE__URL", secret)
        settings = load_settings()

    print(settings)
    print(repr(settings))
    print(settings.model_dump())
    print(settings.model_dump_json())
    printed = capsys.readouterr().out

    assert "database" in printed
    assert secret not in printed
    assert "pass-" not in printed
