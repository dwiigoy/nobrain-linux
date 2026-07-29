#!/usr/bin/env python3
"""Verify the release payload against third-party/android-binaries.lock."""

from __future__ import annotations

import hashlib
from pathlib import Path
import sys
import tomllib
import zipfile


ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "third-party" / "android-binaries.lock"
COMPONENTS = ROOT / "third-party" / "components.toml"


def load_lock():
    records = {}
    for number, raw in enumerate(LOCK.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) != 4:
            raise SystemExit(f"{LOCK}:{number}: expected four pipe-separated fields")
        path, size, digest, component = parts
        if path in records:
            raise SystemExit(f"{LOCK}:{number}: duplicate path: {path}")
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise SystemExit(f"{LOCK}:{number}: invalid SHA-256: {digest}")
        records[path] = (int(size), digest, component)
    return records


def is_audited_payload(path: str) -> bool:
    return (
        path.startswith("lib/arm64-v8a/")
        or path.startswith("assets/native-libs/")
        or path.startswith("assets/pulseaudio/")
        or path == "assets/volume-tools/pamixer"
        or path == "assets/websockify.tar.gz"
        or path == "assets/rootfs.tar.gz"
    )


def main() -> int:
    args = sys.argv[1:]
    strict_provenance = False
    if args and args[0] == "--strict-provenance":
        strict_provenance = True
        args.pop(0)
    if len(args) != 1:
        raise SystemExit(
            "usage: audit-apk-binaries.py [--strict-provenance] "
            "/path/to/nobrain.apk"
        )
    apk = Path(args[0])
    if not apk.is_file():
        raise SystemExit(f"APK not found: {apk}")

    records = load_lock()
    component_data = tomllib.loads(COMPONENTS.read_text(encoding="utf-8"))
    components = component_data.get("components", {})
    unknown_components = sorted({r[2] for r in records.values()} - set(components))
    if unknown_components:
        raise SystemExit("lock references undefined components: " + ", ".join(unknown_components))

    errors = []
    seen = set()
    with zipfile.ZipFile(apk) as archive:
        files = [info.filename for info in archive.infolist() if not info.is_dir()]
        actual_paths = set(files)
        duplicate_paths = sorted({path for path in files if files.count(path) > 1})
        errors.extend(f"duplicate APK path: {path}" for path in duplicate_paths)
        unknown_paths = sorted(path for path in actual_paths if is_audited_payload(path)
                               and path not in records)
        if unknown_paths:
            errors.extend(f"unmapped release payload: {path}" for path in unknown_paths)

        for path, (expected_size, expected_hash, _component) in records.items():
            if path not in actual_paths:
                errors.append(f"missing release payload: {path}")
                continue
            data = archive.read(path)
            seen.add(path)
            if len(data) != expected_size:
                errors.append(
                    f"size mismatch: {path}: {len(data)} != {expected_size}"
                )
            actual_hash = hashlib.sha256(data).hexdigest()
            if actual_hash != expected_hash:
                errors.append(
                    f"SHA-256 mismatch: {path}: {actual_hash} != {expected_hash}"
                )

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    unresolved = sorted({
        component for _size, _digest, component in records.values()
        if components[component].get("provenance") == "unresolved"
    })
    print(f"APK_BINARY_AUDIT_OK files={len(seen)} components={len(components)}")
    if unresolved:
        print("PROVENANCE_GAPS=" + ",".join(unresolved))
        if strict_provenance:
            print(
                "strict provenance audit failed: unresolved components remain",
                file=sys.stderr,
            )
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
