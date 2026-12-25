"""Adding or fixing something must not change the charts people already embed."""
import hashlib, re
from chart import render_svg

INPUT = "the mock series on 2026-12-24, all three modes, without the phone layer"
EXPECTED = "byte-identical SVG. For an intended design change, update the hash and say why in the commit"
CRITICAL = True

SHA256 = {
    "year": "c9171c31df251ff9b72400afd5167a88e2e13d5b38a8b75c3fb3e8a717d1ddf6",
    "month": "eaf19d222ca85dd2d1b52bf7307729e48fd85251ae3fa979ae6bb679544b1241",
    "daily": "73060d1c6028bf65a0f45b36ae349b14c94725d5afe876de871359310172daae",
}

def remove_phone_layer(svg):
    """The phone text is an addition on top. What is left must be the desktop chart as it was."""
    svg = re.sub(r'<style>.*?</style>\n<g class="phone".*?</g>\n', "", svg, flags=re.S)
    return svg.replace(' class="wide"', "")

def run():
    return {f"{mode}: SVG is byte-identical": hashlib.sha256(remove_phone_layer(render_svg(mode=mode)).encode()).hexdigest() == want
            for mode, want in SHA256.items()}
