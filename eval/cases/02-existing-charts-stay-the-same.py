"""Adding or fixing something must not change the charts people already embed."""
import hashlib
from chart import render_svg

INPUT = "the mock series on 2026-12-24, all three modes"
EXPECTED = "byte-identical SVG. For an intended design change, update the hash and say why in the commit"
CRITICAL = True

SHA256 = {
    "year": "51c17d3b3bd8d7ffcd9c05f7d7df7827870fd6ba5db36c7e7946294547b64cd8",
    "month": "5db676bd707259c628e065dacf031a0cff78648199aab9f83f8496a5dae682a2",
    "daily": "4082b2c808b8cb3c82b32eb9778467e7e0be94e0b2b1353f10d16da0fdc42622",
}

def run():
    return {f"{mode}: SVG is byte-identical": hashlib.sha256(render_svg(mode=mode).encode()).hexdigest() == want
            for mode, want in SHA256.items()}
