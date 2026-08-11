#!/usr/bin/env python3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "android/app/src/main/java/com/nobrain/linux/ProotManager.java").read_text(
    encoding="utf-8"
)

for marker in (
    "repairCorruptedSymlinks(ctx)",
    "public static synchronized void prepareRootfs(Context ctx)",
    "hasExistingRootfs(ctx)",
    "hasCurrentRootfsVersion(ctx)",
    "existing rootfs repair failed; data preserved",
    "hasPersistentGuestState(ctx)",
    "persistent guest state exists but etc/os-release is missing",
    "existing Linux data detected; refusing to overwrite it",
    "nobrain-rootfs-repair.log",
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
    "Files.walkFileTree(root",
    "visitFileFailed",
    "FileVisitResult.SKIP_SUBTREE",
    'name.equals("system")',
    'java.nio.file.Paths.get("python3.14")',
    'java.nio.file.Paths.get("gcc")',
    'java.nio.file.Paths.get("14.2")',
    'gcc1421.resolve("cc1")',
    'if (!libcReady || !aclReady)',
    'optional toolchain links need guest repair',
    "rootfs extracted but corrupted symlinks could not be repaired",
):
    if marker not in source:
        raise SystemExit(f"rootfs linker-path repair guard missing: {marker}")

if source.count("repairCorruptedSymlinks(ctx)") < 2:
    raise SystemExit("linker path must be repaired for existing and fresh rootfs installs")
if "Files.walk(root)" in source:
    raise SystemExit("rootfs repair must tolerate unreadable Android mount paths")
if "if (!hasCurrentRootfsVersion(ctx)) {\n            extractRootfs(ctx);" in source:
    raise SystemExit("an existing user rootfs must never be re-extracted on marker mismatch")
if source.index("boolean persistentGuestState = hasPersistentGuestState(ctx)") \
        > source.index("setupBinaries(ctx)", source.index("public static synchronized void prepareRootfs")):
    raise SystemExit("persistent guest detection must run before setup creates fresh support paths")
if 'writeRootfsRepairDiagnostic("existing rootfs preserved; version marker migrated")' not in source:
    raise SystemExit("existing rootfs marker migration must be explicitly non-destructive")

main_activity = (
    ROOT / "android/app/src/main/java/com/nobrain/linux/MainActivity.java"
).read_text(encoding="utf-8")
if "ProotManager.isRootfsExtracted(this)" in main_activity:
    raise SystemExit("rootfs validation must not block the Android main thread")
if 'new Thread(() -> {' not in main_activity or '"rootfs-prepare"' not in main_activity:
    raise SystemExit("rootfs preparation must run on a named background thread")
if "ProotManager.prepareRootfs(this)" not in main_activity:
    raise SystemExit("MainActivity must use serialized rootfs preparation")

print("ROOTFS_LINKER_PATH_REPAIR_OK")
