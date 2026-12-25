"""Adding or fixing something must not change the charts people already embed."""
import hashlib
from chart import render_svg

INPUT = "the mock series on 2026-12-24, all three modes"
EXPECTED = "byte-identical SVG. For an intended design change, update the hash and say why in the commit"
CRITICAL = True

SHA256 = {
    "year": "c9171c31df251ff9b72400afd5167a88e2e13d5b38a8b75c3fb3e8a717d1ddf6",
    "month": "15f4e9d641c1b4975dab0b02ca7cdd43c3ab1eea909c85c562af8776f7bf4787",
    "daily": "73060d1c6028bf65a0f45b36ae349b14c94725d5afe876de871359310172daae",
}

def run():
    return {f"{mode}: SVG is byte-identical": hashlib.sha256(render_svg(mode=mode).encode()).hexdigest() == want
            for mode, want in SHA256.items()}
