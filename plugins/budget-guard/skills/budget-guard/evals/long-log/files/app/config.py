import tomllib
from pathlib import Path


def load(path=Path(__file__).resolve().parent.parent / "settings.toml"):
    with open(path, "rb") as handle:
        return tomllib.load(handle)["server"]
