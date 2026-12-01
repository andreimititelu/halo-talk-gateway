"""Entry point of the voice worker."""

import sys
from collections.abc import Sequence

from halotalk_gateway.entrypoint import start


def main(argv: Sequence[str] | None = None) -> int:
    return start("voice-worker", "halotalk-voice-worker", argv)


if __name__ == "__main__":
    sys.exit(main())
