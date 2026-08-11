# NoBrain Linux 0.1.5 Build 185

Build 185 is the current Sony-tested NoBrain Linux checkpoint. It advances the
public patch version to 0.1.5, the Android `versionCode` to 13, and the runtime
marker to 185.

## Highlights

- Screen Scaling now starts from the intended 96-DPI baseline at 100%. Lower
  percentages increase Linux UI zoom without changing the DWM baseline.
- The Android host exposes its camera and microphone to the Linux guest. The
  camera pipeline uses bounded queues and publishes a PipeWire source for the
  standalone camera and WebRTC consumers.
- Camera2 sensor/display orientation is handled in the Android I420 bridge.
  Sony's 270-degree front sensor is delivered as a portrait 480x640 stream.
- The standalone camera UI is English and horizontally mirrors only the selfie
  preview. Photos, recordings, PipeWire, and WebRTC remain unmirrored.
- Android 10 shared storage is mounted at `/sdcard`, with `~/sdcard` provided as
  a stable Linux shortcut.
- Fresh-install and update paths retain package-manager, SSH, WPS, timezone,
  input, clipboard, and session-persistence repairs from Builds 180-184.

## Device validation

The Build185 payload was installed and validated on a Sony SOV37 running
Android 10 using the initially 0.1.4-labeled checkpoint. The final 0.1.5 APK
differs from that tested artifact only in the binary manifest `versionName` and
signature records; `classes.dex` and every other non-signature entry are
byte-identical. The installed checkpoint reached `Desktop ready`, recent
Android logs contained no fatal exception or fatal signal, and the broader
checkpoint series also passed:

- full `xbps-install -Suy` system update;
- WPS Office and PCManFM installation and launch;
- password SSH and `su` audit;
- screen-off resume, rotation, and Android/Linux clipboard exchange;
- document creation and a 20-minute retained WPS session;
- two-way Android shared-storage access;
- portrait camera preview, PNG photo, and WebM video capture.

## Artifact identity

```text
Version: 0.1.5
Android versionCode: 13
Runtime build: 185
Size: 605054812 bytes
SHA-256: b1f022a7c6a68822be85a42dd14693e774e67d218399679476351746bd8ce395
Signing certificate SHA-256:
1966b79fe9c29c1ae6949f5669301f4862c9d3dead838c00b188e97e8f2355bc
```

The public repository intentionally excludes the signed APK, signing key,
compressed rootfs, media overlay, and compiled ARM64 compatibility libraries.
Those binary inputs and the transitional ZIP-swap assembly limitations are
documented in [BUILDING.md](BUILDING.md) and [LICENSING.md](LICENSING.md).
