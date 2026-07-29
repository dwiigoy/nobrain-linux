#!/usr/bin/env python3
"""Static regression gates for the approved NoBrain Linux 0.1.3 patch."""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
MAIN = (ROOT / "android/app/src/main/java/com/nobrain/linux/MainActivity.java").read_text()
POCKET = (ROOT / "android/app/src/main/java/com/nobrain/linux/PocketService.java").read_text()
LORIE = (ROOT / "android/app/src/main/java/com/termux/x11/LorieView.java").read_text()
CLIPBOARD_C = (
    ROOT / "native/termux-x11/app/src/main/cpp/lorie/clipboard.c"
).read_text()
BUILDER = (ROOT / "tools/build_zip_swap.py").read_text()
CONFIG = (ROOT / "dwm/config.h").read_text()
DWM = (ROOT / "dwm/dwm.c").read_text()


def require(pattern: str, text: str, message: str) -> None:
    if not re.search(pattern, text, re.MULTILINE | re.DOTALL):
        raise AssertionError(message)


def reject(pattern: str, text: str, message: str) -> None:
    if re.search(pattern, text, re.MULTILINE | re.DOTALL):
        raise AssertionError(message)


# DWM exposes one menu key, one terminal key, and Ctrl+Tab window focus.
require(r"\{\s*MODKEY,\s*XK_p,\s*spawn,\s*\{\.v = dmenucmd \}\s*\}",
        CONFIG, "Alt+P menu binding is missing")
require(r"\{\s*ControlMask\|MODKEY,\s*XK_t,\s*spawn,\s*\{\.v = termcmd \}\s*\}",
        CONFIG, "Ctrl+Alt+T terminal binding is missing")
reject(r"XK_z,\s*spawn,\s*\{\.v = dmenucmd", CONFIG,
       "legacy Ctrl+Alt+Z menu binding returned")
reject(r"MODKEY\|ShiftMask,\s*XK_Return,\s*spawn,\s*\{\.v = termcmd", CONFIG,
       "legacy Alt+Shift+Enter terminal binding returned")
require(r"\{\s*ControlMask,\s*XK_Tab,\s*focusstack,\s*\{\.i = \+1 \}",
        CONFIG, "Ctrl+Tab must focus the next window")
require(r"\{\s*ControlMask\|ShiftMask,\s*XK_Tab,\s*focusstack,\s*\{\.i = -1 \}",
        CONFIG, "Ctrl+Shift+Tab must focus the previous window")
reject(r"ControlMask(?:\|ShiftMask)?,\s*XK_Tab,\s*cycletag", CONFIG,
       "Ctrl+Tab must not cycle workspaces")

# Resize arrows move the divider literally, independent of focused-window side.
require(r"case NB_RESIZE_WIDER:\s*/\*.*?\*/\s*m->nbsplitx \+= step;",
        DWM, "Right must move the vertical divider right")
require(r"case NB_RESIZE_NARROWER:\s*/\*.*?\*/\s*m->nbsplitx -= step;",
        DWM, "Left must move the vertical divider left")
require(r"case NB_RESIZE_TALLER:\s*/\*.*?\*/\s*m->nbsplity \+= step;",
        DWM, "Down must move the horizontal divider down")
require(r"case NB_RESIZE_SHORTER:\s*/\*.*?\*/\s*m->nbsplity -= step;",
        DWM, "Up must move the horizontal divider up")
require(r"m->nbsplitx < 25.*?m->nbsplitx > 75", DWM,
        "vertical 25-75 percent clamp is missing")
require(r"m->nbsplity < 25.*?m->nbsplity > 75", DWM,
        "horizontal 25-75 percent clamp is missing")
if "nobrain-dwm-0.1.3-v1" not in DWM or "nobrain-dwm-0.1.3-v1" not in POCKET:
    raise AssertionError("DWM source and runtime migration marker must match")

# xbindkeys is volume-only; Java aliases use isolated copy/paste workers.
for forbidden in (
    "XBINDCLIP",
    "xclip -selection primary -o 2>/dev/null | xclip",
    "xdotool type --clearmodifiers --file -",
):
    if forbidden in POCKET:
        raise AssertionError(f"clipboard xbindkeys binding returned: {forbidden}")
for volume_key in ("XF86AudioRaiseVolume", "XF86AudioLowerVolume", "XF86AudioMute"):
    if volume_key not in POCKET:
        raise AssertionError(f"volume binding is missing: {volume_key}")
for marker in (
    "handleClipboardKeyEvent",
    "handleArmedClipboardChordText",
    "_interceptedClipboardKeys",
    "_xSelectionBg.post",
    "timeout 1 xclip -o -selection primary",
    "pasteAndroidClipboardAfterKeyRelease",
    "_hwCtrlDown || _hwShiftDown || _hwAltDown",
    "|| !_interceptedClipboardKeys.isEmpty()",
    "tryDeliverPendingPaste",
    "byte[] bytes = new byte[0]",
    "final byte[] response = bytes",
    "setAndroidClipboardText(text, \"X11\")",
    "_clipboardManager == cm && _clipboardListener != null",
    "removePrimaryClipChangedListener(_clipboardListener)",
):
    if marker not in LORIE:
        raise AssertionError(f"clipboard safety marker is missing: {marker}")
reject(r"releaseHardwareModifiersForShortcut", LORIE,
       "clipboard shortcuts must not synthesize hardware modifier releases")
require(r"_interceptedClipboardKeys\.remove\(kc\).*?"
        r"_interceptedClipboardKeys\.add\(kc\).*?"
        r"event\.getRepeatCount\(\) > 0",
        LORIE, "clipboard shortcut down/up and repeat guards are missing")
require(r"_xSelectionBg\.post\(.*?ProotManager\.runCommand",
        LORIE, "X selection subprocess must not block native clipboard replies")
require(r"setAndroidClipboardText\(text, \"X11 shortcut\"\);\s*"
        r".*?sendClipboardAnnounce\(\);",
        LORIE, "Java copy must converge Android and X11 clipboard ownership")
require(r"boolean held = _hwCtrlDown \|\| _hwShiftDown \|\| _hwAltDown.*?"
        r"!_interceptedClipboardKeys\.isEmpty\(\).*?"
        r"sendTextEvent\(bytes\)",
        LORIE, "paste must wait for physical shortcut release")
require(r"_mainHandler\.post\(this::sendClipboardAnnounce\);.*?"
        r"if \(_clipboardManager == cm && _clipboardListener != null\) return;",
        LORIE, "native reconnect must announce before listener deduplication")
for marker in (
    "lorieClientStateCallback",
    "ClientStateRetained",
    "ClientStateGone",
    "link = &lorieDataTargetHead",
    "free(stale)",
    "AddCallback(&ClientStateCallback",
):
    if marker not in CLIPBOARD_C:
        raise AssertionError(f"native stale-client cleanup is missing: {marker}")
for marker in (
    "XLORIE_STABLE_SHA256",
    "XLORIE_STALE_CLIENT_CALL_OFF = 0xE5E48",
    "XLORIE_STALE_CLIENT_CALL = bytes.fromhex(\"d2 f1 08 94\")",
    "harden_xlorie_clipboard(f.read())",
):
    if marker not in BUILDER:
        raise AssertionError(f"packaged native clipboard guard is missing: {marker}")

# Hidden navbar has zero reserve and all consumers use one state snapshot.
require(r"return \(_inPip \|\| _hardwareKeyboardPresent\) \? 0",
        MAIN, "hidden navbar must produce a zero bottom reserve")
require(r"private void applyBottomReserve\(boolean resizeX\)", MAIN,
        "central bottom-reserve transaction is missing")
require(r"navBar\.setVisibility\(navbarPx == 0 \? View\.GONE : View\.VISIBLE\)",
        MAIN, "navbar visibility must follow the bottom-reserve snapshot")
require(r"addNavBar\(root, dpToPx\(NAVBAR_HEIGHT_DP\)\)", MAIN,
        "navbar must retain its 48dp layout height while hidden")
require(r"removeCallbacks\(_pendingResizeStart\).*?"
        r"removeCallbacks\(_pendingResizeLayout\).*?"
        r"if \(newW == LorieView\.xResW",
        MAIN, "stale resize callbacks must be cancelled before the no-op check")
reject(r"getInsets\(\s*android\.view\.WindowInsets\.Type\.systemBars",
       MAIN, "immersive X11 geometry must not subtract hidden system bars")
require(r"rootView\.getWidth\(\).*?rootView\.getHeight\(\)",
        MAIN, "geometry must prefer the measured edge-to-edge root view")

print("0.1.3 patch regression gates passed")
