import subprocess
import sys

import pytest

from halotalk_gateway import __version__


@pytest.mark.parametrize(
    ("module", "role"),
    [
        ("halotalk_gateway.control.main", "control"),
        ("halotalk_gateway.voice_worker.main", "voice-worker"),
    ],
)
def test_role_starts_and_prints_its_version(module: str, role: str) -> None:
    result = subprocess.run(  # noqa: S603
        [sys.executable, "-m", module], capture_output=True, text=True, check=True
    )
    assert result.stdout.strip() == f"halotalk-gateway {role} {__version__}"
