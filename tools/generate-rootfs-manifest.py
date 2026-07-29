#!/usr/bin/env python3
"""Generate the public Build 144 package manifest from an XBPS pkgdb plist."""

from __future__ import annotations

import csv
from pathlib import Path
import plistlib
import sys


FIELDS = (
    "pkgname",
    "pkgver",
    "architecture",
    "repository",
    "license",
    "source-revisions",
    "filename-sha256",
)


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit(
            "usage: generate-rootfs-manifest.py "
            "/path/to/pkgdb-0.38.plist /path/to/packages.tsv"
        )

    source = Path(sys.argv[1])
    destination = Path(sys.argv[2])
    with source.open("rb") as handle:
        database = plistlib.load(handle)

    packages = [
        value
        for value in database.values()
        if isinstance(value, dict) and value.get("pkgname") and value.get("pkgver")
    ]
    packages.sort(key=lambda package: package["pkgname"].casefold())

    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=FIELDS,
            delimiter="\t",
            lineterminator="\n",
            extrasaction="ignore",
        )
        writer.writeheader()
        for package in packages:
            writer.writerow(
                {field: package.get(field) or "UNKNOWN" for field in FIELDS}
            )

    missing_license = sum(not package.get("license") for package in packages)
    print(
        f"ROOTFS_MANIFEST_OK packages={len(packages)} "
        f"missing_license_metadata={missing_license} output={destination}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
