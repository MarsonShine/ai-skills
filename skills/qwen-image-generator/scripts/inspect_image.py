"""Check image decoding locally. Never print image contents or source URLs."""

import sys
from PIL import Image


if sys.argv[1:] != ["--check"]:
    with Image.open(sys.stdin.buffer) as image:
        image.load()
        print(f"{image.width}*{image.height}")
