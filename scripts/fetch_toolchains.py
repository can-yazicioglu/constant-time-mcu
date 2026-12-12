#!/usr/bin/env python3
"""Fetch the pinned LLVM release archives and unpack the few files the build needs.

Each archive is checked against the SHA-256 in config/toolchains.json before use.
Archives stay in a cache folder outside the repository. Only clang, lld and the
built-in headers of clang are unpacked, into third_party/toolchains/<name>/,
which git ignores. Nothing fetched here is ever committed. At the end every pin of
config/toolchains.json is checked: the unpacked clang and its headers, the system
clang with its libraries and headers, the linker, the disassembler and Valgrind.

Usage: python3 -I scripts/fetch_toolchains.py [--cache DIR] [NAME ...]
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "toolchains.json"
DEST = ROOT / "third_party" / "toolchains"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url, target):
    part = target.with_name(target.name + ".part")
    with urllib.request.urlopen(url, timeout=120) as resp, open(part, "wb") as out:
        shutil.copyfileobj(resp, out, 1 << 20)
    part.rename(target)


def wanted(rel, major):
    """True for the members we unpack. rel has the top-level folder removed."""
    if rel in (f"bin/clang-{major}", "bin/clang", "bin/lld", "bin/ld.lld"):
        return True
    parts = rel.split("/")
    return len(parts) >= 5 and parts[0] == "lib" and parts[1] == "clang" and parts[3] == "include"


def unpack(archive, out_dir, major):
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    count = 0
    with tarfile.open(archive, mode="r|xz") as tar:
        for member in tar:
            parts = member.name.split("/", 1)
            if len(parts) != 2 or not wanted(parts[1], major):
                continue
            member.name = parts[1]
            tar.extract(member, out_dir, filter="data")
            count += 1
    return count


def describe(clang):
    """The first line of `clang --version`, from a run with only PATH set, like every tool
    run of the harness (ctmcu/toolchains.py, tool_env)."""
    out = subprocess.run([str(clang), "--version"], capture_output=True, text=True, check=True,
                         env={"PATH": "/usr/bin:/bin"})
    return out.stdout.splitlines()[0].strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", default=os.environ.get("CTMCU_CACHE", str(Path.home() / ".cache" / "constant-time-mcu")))
    ap.add_argument("names", nargs="*")
    args = ap.parse_args()

    config = json.loads(CONFIG.read_text())["toolchains"]
    names = args.names or list(config)
    cache = Path(args.cache) / "llvm"
    cache.mkdir(parents=True, exist_ok=True)
    status = 0
    for name in names:
        tc = config[name]
        if tc["kind"] == "system":
            print(f"{name}: system compiler, checked with the pins below")
            continue
        archive = cache / tc["url"].rsplit("/", 1)[1]
        if not archive.exists() or sha256_file(archive) != tc["sha256"]:
            print(f"{name}: downloading {tc['url']}")
            download(tc["url"], archive)
        digest = sha256_file(archive)
        if digest != tc["sha256"] or archive.stat().st_size != tc["bytes"]:
            print(f"{name}: SHA-256 MISMATCH ({digest}), refusing to unpack", file=sys.stderr)
            status = 1
            continue
        out_dir = DEST / name
        n = unpack(archive, out_dir, tc["major"])
        clang = out_dir / "bin" / f"clang-{tc['major']}"
        info = {
            "name": name,
            "archive_sha256": digest,
            "clang_sha256": sha256_file(clang),
            "clang_version": describe(clang),
            "members_unpacked": n,
        }
        (out_dir / "TOOLCHAIN.json").write_text(json.dumps(info, indent=2) + "\n")
        if info["clang_sha256"] != tc["clang_sha256"]:
            print(f"{name}: unpacked clang has SHA-256 {info['clang_sha256']}, pinned {tc['clang_sha256']}",
                  file=sys.stderr)
            status = 1
            continue
        print(f"{name}: OK, {n} files, {info['clang_version']}")
    # every pin of these compilers and of the tools: binaries, libraries, header directories
    sys.path.insert(0, str(ROOT))
    from ctmcu import toolchains
    bad = toolchains.pin_problems(names)
    print(f"pins: {len(toolchains.pinned_files(names))} checked, not matching: {bad or 'none'}")
    return status | (1 if bad else 0)


if __name__ == "__main__":
    sys.exit(main())
