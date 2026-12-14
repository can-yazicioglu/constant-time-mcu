"""The listing in docs/primer.md is the one that scripts/primer_listing.py writes to
docs/primer-listings.txt, shortened only in its layout, and the check of that script fails
when the file differs."""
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


def test_the_listing_check_fails_when_the_file_differs(tmp_path, monkeypatch, capsys):
    # scripts/primer_listing.py --check, on which gate check g6_primer_listing rests, fails
    # when the file is missing or differs from the listing that the script builds and passes
    # when it is the same. Without --check the script writes the listing
    import importlib.util
    spec = importlib.util.spec_from_file_location("primer_listing", ROOT / "scripts" / "primer_listing.py")
    pl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pl)
    out = tmp_path / "docs" / "primer-listings.txt"
    out.parent.mkdir()
    built = "== m4, llvm-23.1.7, -O2\n   10000: movs r0, r1\n"
    monkeypatch.setattr(pl, "ROOT", tmp_path)
    monkeypatch.setattr(pl, "OUT", out)
    monkeypatch.setattr(pl, "listing", lambda: built)
    assert pl.main(["--check"]) == 1
    for text, status in ((built.replace("r1", "r2"), 1), (built + "\n", 1), (built, 0)):
        out.write_text(text)
        assert pl.main(["--check"]) == status, text
    out.unlink()
    assert pl.main([]) == 0 and out.read_text() == built
