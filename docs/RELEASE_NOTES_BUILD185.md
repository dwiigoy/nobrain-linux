# NoBrain Linux 0.1.4 Build 185

Build 185 is the current Sony-tested NoBrain Linux checkpoint. It keeps the
public version at 0.1.4 while advancing the internal Android `versionCode` to
13 and the runtime marker to 185.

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

The release-signed APK was installed on a Sony SOV37 running Android 10. The
installed APK hash matched the candidate, runtime reached `Desktop ready`, and
recent Android logs contained no fatal exception or fatal signal. The broader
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
Version: 0.1.4
Android versionCode: 13
Runtime build: 185
Size: 605054812 bytes
SHA-256: 3d64af3d05faf5fdbeae64a89bf99e1a4b186787f68c579cd0c59136c1fb09bf
Signing certificate SHA-256:
1966b79fe9c29c1ae6949f5669301f4862c9d3dead838c00b188e97e8f2355bc
```

The public repository intentionally excludes the signed APK, signing key,
compressed rootfs, media overlay, and compiled ARM64 compatibility libraries.
Those binary inputs and the transitional ZIP-swap assembly limitations are
documented in [BUILDING.md](BUILDING.md) and [LICENSING.md](LICENSING.md).
