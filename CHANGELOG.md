# Changelog

## 0.1.5 - 2026-08-12

Runtime checkpoint: Build 185.

- Restored the intended 96-DPI baseline at 100% Screen Scaling while keeping
  smaller percentages as progressively larger Linux UI zoom.
- Added Android camera and microphone foreground-service integration, a bounded
  PipeWire camera pipeline, portal support, and an English standalone camera.
- Corrected Sony front-camera sensor orientation to portrait and mirrored only
  the live selfie preview; saved photos, recordings, and WebRTC remain normal.
- Added Android 10 legacy shared-storage mounting with `~/sdcard` pointing to
  Android shared storage.
- Hardened fresh-install SSH access, WPS launcher modes, timezone propagation,
  package metadata repair, input focus, key releases, clipboard handling, and
  session persistence.
- Validated the checkpoint on Sony Android 10 with system update, WPS, PCManFM,
  SSH, storage, rotation, clipboard, screen-off resume, state retention, photo,
  and video tests.

## 0.1.3 - 2026-07-29

- Removed redundant DWM menu and terminal shortcuts. `Alt+P` opens the menu,
  `Ctrl+Alt+T` opens a terminal, and `Ctrl+Tab`/`Ctrl+Shift+Tab` now focus the
  next/previous window without changing workspace.
- Changed keyboard resize mode so arrow keys move the split divider in the
  literal arrow direction while retaining the 25-75 percent limits.
- Removed global xbindkeys and Android `xclip` subprocess clipboard handlers.
  Hardware and toolbar copy/paste now use the same balanced native X11 key and
  selection path.
- Unified hidden-navbar visibility and bottom reserve so the X11 viewport can
  reclaim the full 48dp area, including hardware-keyboard and PiP transitions.
- Fixed an older intermittent 60px bottom strip by sizing XLorie from stable
  immersive Activity bounds instead of subtracting a hidden Android system-bar
  inset whose reported value changes during IME/immersive transitions.
- Fixed rapid copy requests crashing XLorie after a timed-out X11 client left
  an asynchronous clipboard request behind. Native source now removes pending
  targets when clients disconnect, empty Android clipboards always answer the
  request, listener registration is idempotent, and the stable packaged native
  library has a hash-gated guard on the same stale-client error path.
- Fixed Build 156's clipboard regression by restoring the global
  Ctrl+Shift/Alt/Ctrl+Alt C/V aliases without restoring its deadlock. X
  selection reads now use a dedicated worker separate from native Android
  clipboard requests; paste waits until the shortcut key and all physical
  modifiers are released before injecting text.
- Unified clipboard ownership after shortcut-based copies. A successful
  Ctrl+Shift/Alt/Ctrl+Alt copy now explicitly announces the new Android
  clipboard value to X11, so plain Ctrl+V and shortcut paste both use the most
  recently copied text instead of retaining separate old values. Build 158
  passed device tests across FeatherPad, terminal, and Android in both
  directions, including rapid Ctrl+Shift+C without a force-close.
- Kept the Build 144 rootfs package baseline while advancing the patched
  Android/runtime layer to Build 158.
- Added an exact Build 158 binary lock, per-component provenance manifest,
  rootfs package/license inventory, and explicit documentation of the
  corresponding-source gaps deferred to the 0.1.4 build-infrastructure work.

## 0.1.2 - 2026-07-19

- Fixed fresh-install startup stalling at `Preparing application support` by
  detecting an already-patched DWM binary before attempting an in-guest build.
- Made the DWM migration non-blocking on older rootfs installations that do
  not have the Xft development headers required to rebuild DWM.
- Repaired the owner and setuid modes of `su` and `sudo`, plus safe ownership
  and modes for the sudo configuration, on every application start.
- Extended the XBPS update wrapper to repeat that privilege repair after a
  successful package transaction, keeping SSH Access usable after a full
  `sudo xbps-install -Su`.
- Fixed WPS native file choosers opening below their parent export dialog when
  the chooser occupies almost the full X11 screen.
- Verified Build 148 on a true fresh install followed by a full system update,
  WPS installation, SSH key export, and key-only remote audit. The final Build
  150 candidate also passed an update-in-place and canonical WPS reinstall
  while preserving Linux documents and WPS configuration.

## 0.1.1 - 2026-07-19

- Added a canonical first-run/runtime reconciliation step so packaged Chromium,
  WPS installer, shutdown helper, and menu scripts replace stale embedded
  payloads atomically on every start.
- Fixed Chromium profile persistence and lifecycle handling with a stable XDG
  runtime directory, graceful shutdown, and removal of unsafe test flags.
- Fixed WPS PDF export by installing the `tiff5` compatibility library and
  automatically raising native WPS chooser dialogs above the desktop.
- Changed DWM pointer behavior to click-to-focus so entering a window no longer
  steals keyboard focus.
- Added a one-time in-guest DWM rebuild from the packaged canonical source so
  update-in-place users receive click-to-focus without rootfs replacement.
- Preserved existing Linux data during update-in-place; this patch does not
  force rootfs re-extraction.
- Made SSH key/config exchange fail closed unless Android shared storage is
  actually mounted, with an explicit All-files-access/restart instruction
  instead of silently writing to an app-specific fallback directory.

## 0.1.0 - 2026-07-17

First public pre-release, based on runtime Build 144.

- Added the Android-hosted XLorie display and customized DWM desktop.
- Added Android keyboard, external mouse, clipboard, workspace navigation,
  custom tiling, and interactive resize support.
- Added persistent owner-controlled SSH access with Key, Password, and Custom
  modes.
- Added startup readiness reporting, NoBrain menu, package update wrapper, and
  persistent Chromium profile handling.
- Fixed paired native key releases so modified virtual-keyboard input cannot
  leave repeating X11 keys behind.
- Fixed external mouse detection so a mouse does not suppress the Android
  virtual keyboard.
- Fixed WPS installation launcher and terminal scrollback behavior.
