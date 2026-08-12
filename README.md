<p align="center">
  <img src="assets/nobrain-icon.png" width="180" alt="NoBrain Linux logo">
</p>

<h1 align="center">NoBrain Linux</h1>

<p align="center">
  Turn your Android phone or tablet into a Linux desktop.<br>
  <strong>No root. No complicated setup. No brain required.</strong>
</p>

<p align="center">
  <a href="../../releases/tag/v0.1.5">Download the APK</a> ·
  <a href="#installation">Installation</a> ·
  <a href="../../issues">Report a problem</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Android-9%2B-3DDC84?logo=android&logoColor=white" alt="Android 9 or newer">
  <img src="https://img.shields.io/badge/Architecture-ARM64-blue" alt="ARM64 only">
  <img src="https://img.shields.io/badge/Status-prerelease-orange" alt="Prerelease">
</p>

NoBrain Linux gives an Android device a usable Linux desktop in an APK. Install
it, open it, connect a mouse or keyboard if you like, and get a Linux terminal,
desktop Chromium, development tools, and Android-friendly integration—without
rooting the device.

## See it in action

> **Demo placeholder:** this repository currently has no suitable application
> screenshot or GIF. A real desktop capture belongs here; no fake screenshot is
> used.

## Download NoBrain Linux

The current public release is **NoBrain Linux 0.1.5**. Its runtime checkpoint
is documented as Build 185 in the release notes.

**[Download `nobrain-linux-0.1.5.apk` from Releases](../../releases/tag/v0.1.5)**

Do not download GitHub's automatically generated source ZIP when you want to
install the app.

```text
SHA-256: b1f022a7c6a68822be85a42dd14693e774e67d218399679476351746bd8ce395
```

NoBrain is an experimental personal project, not a production-ready Android
distribution. It has been tested primarily on a **Nubia Neo 5G running Android
13**, a **Huawei MatePad 11.5 (2024)**, and a **Sony SOV37 running Android
10**. Other ARM64 devices need broader testing.

Before installing, make sure the device is ARM64 (`arm64-v8a`), runs Android 9
or newer, has about 2 GB free for installation and first startup, and can reach
the internet during initial package setup. More free space is recommended for
Linux applications and package updates.

## What can I do with it?

- Use a Linux desktop on Android with a terminal and desktop applications.
- Browse with desktop **Chromium**, with a persistent profile, bookmarks,
  cookies, and login sessions.
- Work with Linux tools including **Python, GCC, Git, and OpenSSH**.
- Use a physical mouse and keyboard, the Android virtual keyboard, clipboard
  sharing, resize/scaling controls, and Android-hosted storage integration.
- Use the Android front camera from Linux applications through the local
  PipeWire/WebRTC bridge, with portrait correction and a mirrored selfie
  preview in the standalone camera app.
- Manage apps, pins, scaling, storage, SSH access, and shutdown from the
  NoBrain menu.
- Optionally install additional applications such as Chromium and WPS Office.

NoBrain is for people who want Linux tools on a phone or tablet, like tinkering
with Linux, or want a small portable desktop to explore. It is also for people
who would rather try an APK than spend an afternoon assembling a mobile Linux
stack. No brain required; curiosity recommended.

## Installation

1. Download the APK from the [0.1.5 release](../../releases/tag/v0.1.5).
2. Allow APK installation from your browser or file manager when Android asks.
3. Install and open NoBrain Linux.
4. Grant the requested camera, microphone, and storage permissions. On Android
   10, the Linux shortcut `~/sdcard` maps to Android shared storage.
5. Keep the app open until the status says **Desktop ready**.

You do not need root, and ADB is not required after installation. Android 12+
users running many Linux processes may also need **Developer options → Disable
child process restrictions**, when that setting is available. It is not needed
for a basic desktop session. See the [installation Wiki](https://github.com/dwiigoy/nobrain-linux/wiki/Installation-and-Updates#android-child-process-restrictions)
for the optional ADB fallback, trade-offs, and recovery steps.

An update signed with the same NoBrain release certificate preserves the Linux
home directory and application data. Back up your data before updating from an
unofficial or differently signed build.

## Technical overview

NoBrain combines:

- a **Void Linux ARM64** userspace and XBPS package manager;
- **PRoot**, so the Linux environment runs without Android root access;
- a customized **DWM** window manager; and
- an Android-hosted **X11 server** based on XLorie/Termux:X11.

The Android app owns the Activity, foreground service, display surface, input
bridge, audio process, lifecycle, and PRoot process. The Linux guest provides
the desktop, terminal, menu, package wrappers, SSH policy, and Android command
bridge. The extracted guest rootfs and `/home/nobrain` are kept in Android
private app storage. For the fuller architecture, see
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Current limitations

- **ARM64 only** (`arm64-v8a`). x86 and 32-bit Android are not supported.
- Desktop Linux apps run through PRoot and X11; they are not native Android
  applications.
- GPU acceleration and hardware video decoding are limited by the
  Android/X11 integration and device drivers. No GPU acceleration is promised.
- Performance, stability, and compatibility vary by device. The tested-device
  list above is not a claim of broad compatibility.
- The public source does not yet produce the full release APK with one command.
  Several third-party Android binaries and the Build 144 base rootfs still
  require pinned source/build reconstruction; see the licensing audit.
- A harmless diagnostic path still looks for a PulseAudio log under an old
  package name; audio itself runs normally.

## Security

Read [SECURITY.md](SECURITY.md) before exposing services or sharing an APK.
NoBrain currently assumes one trusted owner per Android installation.

Fresh-install passwords for both `nobrain` and `root` are `nobrain`. **Change
them after installation:**

```bash
passwd
sudo passwd root
```

SSH is key-only by default, listens on port `2223`, allows the `nobrain` user,
and rejects direct root login. Export the per-install key through
`nobrain-menu → SSH Access → Key`, then connect from another device:

```bash
ssh -i ~/.ssh/nobrain_ed25519 -p 2223 nobrain@DEVICE_IP
```

The `nobrain` account has passwordless sudo because NoBrain currently uses a
single-owner device model. It is not a multi-user security boundary. Use
GitHub's [private security advisory](../../security/advisories/new) for
vulnerabilities that should not be public before a fix exists.

`Export key` writes to `Internal storage/Download/NoBrain-SSH` only when
Android shared storage is genuinely mounted. Otherwise the operation fails
with instructions to grant **All files access** and restart NoBrain; it does
not silently place a private key in an app-specific fallback directory.

## AI disclosure and creator note

NoBrain Linux was created 100% with AI by someone who is not a professional
programmer, software developer, or IT professional—just someone who loves
Linux. It is a personal project and far from perfect. Bug reports, criticism,
ideas, and feedback are welcome through [GitHub Issues](../../issues). The
creator is [@dwi.dot.yogi on Instagram](https://www.instagram.com/dwi.dot.yogi/).

## Build and development

The repository intentionally excludes APK files, signing keys, Microsoft fonts,
the compressed rootfs/media overlay, generated reports, account data, and
private development notes. Start with [docs/BUILDING.md](docs/BUILDING.md) for the public build
path, then see:

```text
android/                 Android application source
dwm/                     NoBrain DWM modifications
native/termux-x11/       XLorie/Termux:X11 fork source
runtime/                 Menu, terminal, SSH, and package wrappers
rootfs/                  Build 144 package manifest and rootfs notes
third-party/             APK binary lock and component provenance manifest
LICENSES/                License index and redistributable license texts
tools/                   Dependency fetch, assembly, alignment, and signing
docs/                    Architecture and build documentation
```

- [CHANGELOG.md](CHANGELOG.md) for the project history;
- [docs/RELEASE_NOTES_BUILD185.md](docs/RELEASE_NOTES_BUILD185.md) for the
  current checkpoint details;
- [THIRD_PARTY.md](THIRD_PARTY.md) for bundled components and provenance; and
- [docs/LICENSING.md](docs/LICENSING.md) for the artifact and corresponding-
  source audit.

The 0.1.5 release is not currently claimed to be byte-for-byte reproducible,
and known corresponding-source gaps remain documented.

## License and acknowledgements

NoBrain's Android and runtime modifications are released under GPL-3.0.
Termux:X11-derived code retains GPL-3.0, while DWM retains the MIT/X Consortium
license. Bundled distributions contain additional components under their own
licenses. See the [license index](LICENSES/README.md),
[LICENSE](LICENSE), and [third-party component list](THIRD_PARTY.md).
