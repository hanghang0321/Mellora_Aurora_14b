"""Verify a flat model directory against its SHA256SUMS release manifest."""

import argparse
import hashlib
from pathlib import Path
import re
import stat
import sys


MANIFEST = "SHA256SUMS"
CHECKSUM_LINE = re.compile(r"([0-9a-fA-F]{64}) [ *]([a-zA-Z0-9_.-]+)")
WINDOWS_DEVICE = re.compile(r"CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9]", re.IGNORECASE)


def is_link(file_stat):
    return stat.S_ISLNK(file_stat.st_mode) or bool(
        getattr(file_stat, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def read_manifest(path):
    hashes = {}
    names = {MANIFEST.casefold()}
    with path.open("r", encoding="utf-8") as manifest:
        for number, line in enumerate(manifest, 1):
            entry = CHECKSUM_LINE.fullmatch(line.rstrip("\n"))
            if entry is None:
                raise ValueError(f"Malformed checksum entry on line {number}")
            digest, name = entry.groups()
            if name.startswith("-") or name.rstrip(".") != name or WINDOWS_DEVICE.fullmatch(name.split(".")[0]):
                raise ValueError(f"Unsafe file name on checksum line {number}")
            canonical = name.casefold()
            if canonical in names:
                raise ValueError(f"Repeated or self-referential checksum entry on line {number}")
            names.add(canonical)
            hashes[name] = digest.lower()
    if not hashes:
        raise ValueError("The checksum manifest is empty")
    return hashes


def find_files(root, allow_hf_cache):
    files = {}
    by_name = set()
    for path in root.iterdir():
        metadata = path.lstat()
        if is_link(metadata):
            raise ValueError(f"Symbolic link or reparse point: {path.name!r}")
        if allow_hf_cache and path.name == ".cache" and stat.S_ISDIR(metadata.st_mode):
            entries = list(path.iterdir())
            if len(entries) == 1 and entries[0].name == "huggingface":
                cache_metadata = entries[0].lstat()
                if stat.S_ISDIR(cache_metadata.st_mode) and not is_link(cache_metadata):
                    continue
        if not stat.S_ISREG(metadata.st_mode):
            raise ValueError(f"Unexpected non-regular file: {path.name!r}")
        if path.name.casefold() in by_name:
            raise ValueError(f"File names conflict on a case-insensitive system: {path.name!r}")
        by_name.add(path.name.casefold())
        files[path.name] = path
    return files


def verify(root, allow_hf_cache):
    metadata = root.lstat()
    if not stat.S_ISDIR(metadata.st_mode) or is_link(metadata):
        raise ValueError("The model root must be a real directory")
    files = find_files(root, allow_hf_cache)
    if MANIFEST not in files:
        raise ValueError(f"Missing {MANIFEST}")
    expected = read_manifest(files.pop(MANIFEST))
    missing = expected.keys() - files.keys()
    unexpected = files.keys() - expected.keys()
    if missing:
        print(f"Missing files: {sorted(missing)!r}", file=sys.stderr)
    if unexpected:
        print(f"Files outside the checksum manifest: {sorted(unexpected)!r}", file=sys.stderr)
    if missing or unexpected:
        return False

    verified = True
    for name, digest in expected.items():
        with files[name].open("rb") as artifact:
            computed = hashlib.file_digest(artifact, "sha256").hexdigest()
        if computed == digest:
            print(f"OK {name}")
        else:
            print(f"SHA-256 mismatch: {name}", file=sys.stderr)
            verified = False
    if verified:
        print(f"Verified {len(expected)} files against {MANIFEST}.")
    return verified


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path, help="Directory containing SHA256SUMS")
    parser.add_argument("--allow-hf-cache", action="store_true", help="Exclude local Hugging Face download metadata under .cache/huggingface")
    args = parser.parse_args()
    try:
        return 0 if verify(args.model_dir, args.allow_hf_cache) else 1
    except (OSError, ValueError) as error:
        print(f"Verification failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
