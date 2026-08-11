#!/usr/bin/env python3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "android/app/src/main/java/com/nobrain/linux/MainActivity.java"
text = SOURCE.read_text()

for marker in (
    "root.addOnLayoutChangeListener",
    "private void scheduleDisplayResizeConvergence()",
    "private void resizeXForCurrentDisplayOrViewport()",
    "handler.postDelayed(_pendingDisplayResizeConvergence, 120L)",
    "rootView.getWidth()",
    "rootView.getHeight()",
    "_preferWindowMetricsForResize",
    "getCurrentWindowMetrics().getBounds()",
):
    if marker not in text:
        raise SystemExit(f"PiP resize convergence marker missing: {marker}")

listener_start = text.index("root.addOnLayoutChangeListener")
listener_end = text.index("});", listener_start)
listener = text[listener_start:listener_end]
if "scheduleDisplayResizeConvergence();" not in listener:
    raise SystemExit("root size changes must schedule X11 resize convergence")

resume_start = text.index("protected void onResume()")
resume_end = text.index("public void onWindowFocusChanged", resume_start)
resume = text[resume_start:resume_end]
if "scheduleDisplayResizeConvergence();" not in resume:
    raise SystemExit("resume must retry display resize convergence")
if "_preferWindowMetricsForResize = true;" not in resume:
    raise SystemExit("resume must prefer current WindowMetrics during convergence")
if "onPictureInPictureModeChanged" in text or "supportsPictureInPicture" in text:
    raise SystemExit("accepted Build185 source must not restore the retired PiP path")

converge_start = text.index("private void resizeXForCurrentDisplayOrViewport()")
converge_end = text.index("private void applyRequestedViewport", converge_start)
converge = text[converge_start:converge_end]
if "_activeViewportW > 0 && _activeViewportH > 0" not in converge:
    raise SystemExit("display convergence must preserve an active Linux viewport request")
if "applyRequestedViewport(_activeViewportW, _activeViewportH)" not in converge:
    raise SystemExit("active Linux viewport request must be reapplied after layout changes")

print("Window resize convergence regression checks passed")
