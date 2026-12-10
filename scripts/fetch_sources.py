#!/usr/bin/env python3
"""Fetch the pinned third-party sources listed in config/sources.json.

The Kyber reference code is fetched with git at two pinned commits. The barrier
headers are fetched as single files at pinned tags and are only read, never
compiled. Every file is checked against its recorded SHA-256. Everything lands in
third_party/sources/, which git ignores. Nothing fetched here is committed.

Usage: python3 -I scripts/fetch_sources.py
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "sources.json"
DEST = ROOT / "third_party" / "sources"


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def fetch_kyber(name, spec):
    out = DEST / name
    if out.exists():
        shutil.rmtree(out)
    with tempfile.TemporaryDirectory() as tmp:
        git("init", "-q", cwd=tmp)
        git("remote", "add", "origin", spec["repo"], cwd=tmp)
        git("fetch", "-q", "--depth", "1", "origin", spec["commit"], cwd=tmp)
        head = subprocess.run(["git", "rev-parse", "FETCH_HEAD"], cwd=tmp, capture_output=True, text=True, check=True).stdout.strip()
        if head != spec["commit"]:
            raise SystemExit(f"{name}: fetched {head}, expected {spec['commit']}")
        ok = True
        for rel, digest in spec["files"].items():
            data = subprocess.run(["git", "show", f"FETCH_HEAD:{rel}"], cwd=tmp, capture_output=True, check=True).stdout
            if sha256_bytes(data) != digest:
                print(f"{name}: SHA-256 MISMATCH for {rel}", file=sys.stderr)
                ok = False
                continue
            target = out / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    return ok


def fetch_file(name, spec):
    with urllib.request.urlopen(spec["url"], timeout=60) as resp:
        data = resp.read()
    if sha256_bytes(data) != spec["sha256"]:
        print(f"{name}: SHA-256 MISMATCH", file=sys.stderr)
        return False
    target = DEST / "barriers" / name / Path(spec["url"]).name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return True


def main():
    config = json.loads(CONFIG.read_text())
    ok = True
    for name, spec in config["kyber"].items():
        good = fetch_kyber(name, spec)
        print(f"{name}: {'OK' if good else 'FAILED'} ({len(spec['files'])} files at {spec['commit'][:12]})")
        ok &= good
    for name, spec in config["barriers"].items():
        good = fetch_file(name, spec)
        print(f"{name}: {'OK' if good else 'FAILED'}")
        ok &= good
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
