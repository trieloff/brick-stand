"""Build the bricks: uv run python -m brick [--process fdm] [--tent 38] ..."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import fields
from pathlib import Path

from .config import Config
from .export import export


def main() -> None:
    parser = argparse.ArgumentParser(prog="brick", description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("output"))
    for f in fields(Config):
        flag = "--" + f.name.replace("_", "-")
        if f.name == "side":
            parser.add_argument(flag, choices=("left", "right", "both"), default="both")
        else:
            parser.add_argument(flag, type=type(f.default), default=f.default, help=f"default {f.default}")
    args = vars(parser.parse_args())
    out, side = args.pop("out"), args.pop("side")
    try:
        configs = [Config(side=s, **args) for s in (("left", "right") if side == "both" else (side,))]
    except ValueError as error:
        parser.error(str(error))
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(len(configs)) as pool:
        for line in pool.map(export, configs, [out] * len(configs)):
            print(line)


if __name__ == "__main__":
    main()
