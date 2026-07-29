# NoBrain Linux 0.1.3

NoBrain Linux 0.1.3 is the Build 158 patch release. It keeps the Build 144 Void
rootfs package baseline and updates the Android, XLorie clipboard, DWM, and
desktop integration layers.

## What changed

- `Alt+P`, `Ctrl+Alt+T`, and `Ctrl+Tab`/`Ctrl+Shift+Tab` are the canonical
  menu, terminal, and next/previous-window shortcuts.
- Resize arrows now move the tiled divider in the literal arrow direction.
- Hidden Android navigation no longer leaves the intermittent bottom
  framebuffer strip.
- Clipboard synchronization now converges ordinary and shortcut paste on the
  most recently copied value.
- Asynchronous clipboard targets are cleaned up when their X11 client exits,
  preventing the rapid-copy stale-client crash.
- The release source adds a binary hash lock, third-party provenance manifest,
  license index, and extended Void package inventory.

## Device validation

Build 158 passed update-in-place device testing across Android, FeatherPad, and
the terminal in both clipboard directions. Rapid `Ctrl+Shift+C` testing did not
force-close the application. The shortcut, focus, divider-resize, hidden-navbar,
and full-screen behavior was also exercised on the target device.

## Artifact identity

The tested candidate is recorded in `third-party/release-artifact.toml`:

```text
Runtime build: 158
Size: 594568475 bytes
SHA-256: 0bd469587ff1caed0b41a72b2f07b7faa80b131db0d86dce2de9665b7c0449c8
Signing certificate SHA-256:
1966b79fe9c29c1ae6949f5669301f4862c9d3dead838c00b188e97e8f2355bc
```

## Source and licensing status

The binary hash audit passes for all 87 tracked Android-side payloads. This
release is described as **source-available with known provenance gaps**, not
source-complete or byte-for-byte reproducible. Exact build provenance for the
legacy PulseAudio/VirGL bundle, a clean packaged XLorie rebuild, the historical
Void base-rootfs recipe, and related source archiving are scheduled for the
0.1.4 build-infrastructure patch.

See `docs/LICENSING.md` for the detailed assessment. WPS Office remains an
optional proprietary third-party download and is not bundled in the APK.
