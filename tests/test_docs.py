"""The listing in docs/primer.md is the one that scripts/primer_listing.py writes to
docs/primer-listings.txt, shortened only in its layout."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINE = re.compile(r"^\s+([0-9a-f]+):\s+(.*)$")


def _sections(lines, header):
    out, current = {}, None
    for line in lines:
        m = header.match(line)
        if m:
            current = m.group(1)
            out[current] = []
            continue
        m = LINE.match(line)
        if current and m:
            text = re.split(r" <| @", m.group(2))[0]
            out[current].append((m.group(1), " ".join(text.split())))
    return out


def test_primer_listing_matches_the_listings_file():
    primer = (ROOT / "docs" / "primer.md").read_text()
    block = primer.split("```\n== ", 1)[1].split("```", 1)[0]
    shown = _sections(("== " + block).splitlines(), re.compile(r"^== (\w+)(?: \(.*\))?$"))
    written = _sections((ROOT / "docs" / "primer-listings.txt").read_text().splitlines(),
                        re.compile(r"^== (\w+), llvm-23\.1\.7, -O2$"))
    assert shown and set(shown) <= set(written)
    for profile, lines in shown.items():
        assert lines == written[profile], profile
