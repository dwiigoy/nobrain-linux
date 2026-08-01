#!/usr/bin/env python3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "android/app/src/main/java/com/nobrain/linux/ProotManager.java").read_text(
    encoding="utf-8"
)

for marker in (
    "repairCorruptedSymlinks(ctx)",
    'root.resolve("usr/lib64")',
    'root.resolve("usr/lib/libacl.so.1")',
    'root.resolve("usr/bin/python3")',
    'root.resolve("usr/bin/python3.14")',
    'root.resolve("usr/bin/cc")',
    'root.resolve("usr/bin/gcc")',
    'aarch64-linux-gnu/14.2.1',
    'value.endsWith("0001")',
    "value.substring(0, value.length() - 4)",
    "Files.readSymbolicLink(link)",
    "Files.createSymbolicLink(link, corrected)",
    'java.nio.file.Paths.get("python3.14")',
    'java.nio.file.Paths.get("gcc")',
    'java.nio.file.Paths.get("14.2")',
    'gcc1421.resolve("cc1")',
    "rootfs extracted but corrupted symlinks could not be repaired",
):
    if marker not in source:
        raise SystemExit(f"rootfs linker-path repair guard missing: {marker}")

if source.count("repairCorruptedSymlinks(ctx)") < 2:
    raise SystemExit("linker path must be repaired for existing and fresh rootfs installs")

print("ROOTFS_LINKER_PATH_REPAIR_OK")
