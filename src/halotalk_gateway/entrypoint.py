"""Start-up shared by the two roles of the gateway."""

import argparse
from collections.abc import Sequence

from halotalk_gateway import __version__


def start(role: str, prog: str, argv: Sequence[str] | None) -> int:
    """Parse the command line for a role and announce it."""
    banner = f"halotalk-gateway {role} {__version__}"
    parser = argparse.ArgumentParser(prog=prog, description=f"halo:talk gateway, {role} role")
    parser.add_argument("--version", action="version", version=banner)
    parser.parse_args(argv)
    print(banner)
    return 0
