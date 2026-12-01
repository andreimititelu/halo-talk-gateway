"""Gateway configuration, loaded from a YAML file and the environment.

Environment variables start with ``HALOTALK_`` and use ``__`` between levels,
for example ``HALOTALK_DATABASE__URL``. They take precedence over the file.
The file is named by the ``config_file`` argument or by ``HALOTALK_CONFIG``.

Secret values are held as ``SecretStr`` so that printing, logging or dumping
the configuration shows a mask instead of the value.
"""

import os
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, SecretStr
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    YamlConfigSettingsSource,
)

CONFIG_FILE_VARIABLE = "HALOTALK_CONFIG"


class ConfigError(Exception):
    """The configuration could not be loaded."""


class DatabaseSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # The address holds the password, so the whole value is treated as secret.
    url: SecretStr


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="HALOTALK_",
        env_nested_delimiter="__",
        extra="forbid",
    )

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    database: DatabaseSettings | None = None


def load_settings(config_file: Path | str | None = None) -> Settings:
    """Load configuration from the environment and, when one is named, a file."""
    named = config_file if config_file is not None else os.environ.get(CONFIG_FILE_VARIABLE)
    path = Path(named) if named else None
    if path is not None and not path.is_file():
        raise ConfigError(f"Configuration file not found: {path}")

    class _FileAndEnvironment(Settings):
        @classmethod
        def settings_customise_sources(
            cls,
            settings_cls: type[BaseSettings],
            init_settings: PydanticBaseSettingsSource,
            env_settings: PydanticBaseSettingsSource,
            dotenv_settings: PydanticBaseSettingsSource,
            file_secret_settings: PydanticBaseSettingsSource,
        ) -> tuple[PydanticBaseSettingsSource, ...]:
            # Earlier sources win: the environment overrides the file.
            if path is None:
                return (env_settings,)
            return (env_settings, YamlConfigSettingsSource(settings_cls, yaml_file=path))

    return Settings.model_validate(_FileAndEnvironment().model_dump())
