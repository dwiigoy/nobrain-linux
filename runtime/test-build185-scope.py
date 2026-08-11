#!/usr/bin/env python3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_RUNTIME = ROOT / "runtime"
SERVICE = (ROOT / "android/app/src/main/java/com/nobrain/linux/PocketService.java").read_text()
MEDIA = (ROOT / "android/app/src/main/java/com/nobrain/linux/MediaBridge.java").read_text()
PROOT = (ROOT / "android/app/src/main/java/com/nobrain/linux/ProotManager.java").read_text()
MANIFEST = (ROOT / "android/app/src/main/AndroidManifest.xml").read_text()
GRADLE = (ROOT / "android/app/build.gradle").read_text()
BUILDER = (ROOT / "tools/build_zip_swap.py").read_text()
CHROMIUM = (PUBLIC_RUNTIME / "chromium").read_text()
PIPELINE = (PUBLIC_RUNTIME / "nobrain-media-start").read_text()
CAMERA = (PUBLIC_RUNTIME / "nobrain-camera").read_text()
CAMERA_HTML = (PUBLIC_RUNTIME / "nobrain-camera.html").read_text()

for marker, text in (
    ("versionCode 13", GRADLE),
    ("TARGET_VERSION_CODE = 13", BUILDER),
    ("BUILD=185", SERVICE),
    ("Build 185 - X11 :4 | SSH managed", SERVICE),
    ("MediaBridge Build 185 initialized", MEDIA),
):
    if marker not in text:
        raise SystemExit(f"Build185 identity marker missing: {marker}")

for marker, text in (
    ('android:requestLegacyExternalStorage="true"', MANIFEST),
    ('android.os.Build.VERSION.SDK_INT <= android.os.Build.VERSION_CODES.Q', PROOT),
    ('android.Manifest.permission.WRITE_EXTERNAL_STORAGE', PROOT),
    ('return "/storage/emulated/0"', PROOT),
    ('for SDCARD_HOME in /root /home/nobrain', SERVICE),
    ('ln -s /sdcard', SERVICE),
    ("requestLegacyExternalStorage=true", BUILDER),
    ("legacy_attr_rid = 0x01010603", BUILDER),
):
    if marker not in text:
        raise SystemExit(f"Build184 Android shared-storage fix missing: {marker}")

pipeline = "queue leaky=downstream max-size-buffers=1 max-size-bytes=0 max-size-time=0"
sink = "pipewiresink mode=provide sync=true async=false client-name=NoBrainCamera"
if pipeline not in PIPELINE or sink not in PIPELINE:
    raise SystemExit("Build184 camera pipeline is not the validated bounded async=false variant")
for marker in (
    'rawvideoparse format=i420 width="$camera_width" height="$camera_height" framerate=15/1',
    "python3 /usr/local/libexec/nobrain-portal-access.py",
):
    if marker not in PIPELINE:
        raise SystemExit(f"Build184 camera runtime marker missing: {marker}")
if "y4mdec" in PIPELINE:
    raise SystemExit("Build184 camera pipeline must not depend on y4mdec")
if 'args.add("--sysvipc")' in PROOT:
    raise SystemExit("Build184 must bypass the denied PRoot SysV IPC helper")

for marker in (
    "publishCameraOrientation",
    "CameraCharacteristics.SENSOR_ORIENTATION",
    "CameraCharacteristics.LENS_FACING",
    "nobrain-camera-rotation",
):
    if marker not in MEDIA:
        raise SystemExit(f"Build184 Android camera-orientation marker missing: {marker}")
for marker in (
    "rotateI420",
    "rotatePlane",
    "cameraRotationDegrees",
    "camera_width=480",
    "camera_height=640",
    "flip=%s; output=%sx%s",
):
    if marker not in PIPELINE and marker not in MEDIA:
        raise SystemExit(f"Build184 portrait pipeline marker missing: {marker}")
if "videoflip" in PIPELINE:
    raise SystemExit("Build184 must not require the unavailable guest videoflip plugin")

for asset in ("nobrain-camera", "nobrain-camera.desktop", "nobrain-camera.html",
              "nobrain-camera.svg"):
    if not (PUBLIC_RUNTIME / asset).is_file():
        raise SystemExit(f"NoBrain Camera asset missing: {asset}")
    if f'"assets/{asset}"' not in BUILDER:
        raise SystemExit(f"ZIP-swap builder does not package: {asset}")
    if f'"{asset}"' not in SERVICE:
        raise SystemExit(f"PocketService does not stage: {asset}")

for asset in ("assets/install-wps", "assets/nobrain-ssh-access"):
    if asset not in BUILDER:
        raise SystemExit(f"Build183 must replace canonical runtime asset: {asset}")

for marker in (
    "NOBRAIN_CHROMIUM_PROFILE",
    "/usr/local/share/nobrain-camera/index.html",
    'file://${camera_page}?revision=${camera_revision}',
):
    if marker not in CAMERA and marker not in CHROMIUM:
        raise SystemExit(f"isolated camera launcher marker missing: {marker}")
if ".config/nobrain-camera" not in CAMERA:
    raise SystemExit("NoBrain Camera must use its own Chromium profile")
if "--use-fake-ui-for-media-stream" not in CAMERA:
    raise SystemExit("NoBrain Camera must auto-allow its isolated local media stream")
for marker in (
    "Camera not started",
    "Start Camera",
    "Take Photo",
    "Start Recording",
    "Stop &amp; Save",
    "MediaRecorder",
    "image/png",
    "video/webm",
):
    if marker not in CAMERA_HTML:
        raise SystemExit(f"NoBrain Camera feature missing: {marker}")
for untranslated in ("Kamera", "Mulai", "Ambil", "Rekam", "Simpan", "Gagal"):
    if untranslated in CAMERA_HTML:
        raise SystemExit(f"NoBrain Camera UI is not fully English: {untranslated}")
if "camera_revision=$(cksum" not in CAMERA or "?revision=${camera_revision}" not in CAMERA:
    raise SystemExit("Build184 camera launcher must cache-bust updated local UI assets")

for marker in (
    "Intent.ACTION_TIMEZONE_CHANGED",
    "TimeZone.getDefault().getID()",
    "usr/share/zoneinfo",
    'zone = "UTC"',
    'new java.io.File(etc, "localtime")',
    'new java.io.File(etc, "timezone")',
):
    if marker not in SERVICE:
        raise SystemExit(f"managed timezone marker missing: {marker}")

for launcher in ("wps-writer", "et", "wpp"):
    if f'chmod 755 /usr/local/bin/{launcher}' not in SERVICE:
        raise SystemExit(f"deterministic WPS launcher mode missing: {launcher}")

for path in ("nobrain-portal-access.py", "nobrain.portal", "portals.conf"):
    if not (PUBLIC_RUNTIME / path).is_file():
        raise SystemExit(f"Build184 portal source missing: runtime/{path}")
for marker in ("NOBRAIN_MEDIA_OVERLAY", "NOBRAIN_NETLINK_COMPAT"):
    if marker not in BUILDER:
        raise SystemExit(f"Build185 public binary-input override missing: {marker}")

if '#preview { transform: scaleX(-1); }' not in CAMERA_HTML:
    raise SystemExit("Build185 front-camera preview must be mirrored in the standalone UI")

print("BUILD185_SCOPE_OK")
