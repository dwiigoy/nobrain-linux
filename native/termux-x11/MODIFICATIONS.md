# NoBrain XLorie modifications

NoBrain embeds a GPL-3.0 Termux:X11/XLorie fork. Relative to the upstream
project, this tree contains Android integration and runtime-specific changes
including:

- embedding XLorie in the NoBrain Activity and package namespace;
- Android surface lifecycle/reconnect handling;
- dynamic display sizing, viewport pan, PiP, immersive mode, and navbar/IME
  integration;
- hardware keyboard, virtual modifier, mouse, touch, and DWM command handling;
- bidirectional Android/X11 clipboard integration;
- cleanup of pending clipboard targets when an X11 client disconnects;
- stale-client and reconnect safeguards used by runtime Build 158.

The exact source diff for a release is the difference between the tagged
NoBrain source and the upstream base selected for that tag. Dependency commits
are recorded in `dependencies.lock`.

Build 158 currently packages a rendering-proven prebuilt XLorie object and
applies one hash-gated ARM64 NOP at file offset `0xE5E48` to suppress the stale
client error notification after requester teardown. The canonical source
implements the semantic fix by removing dead pending targets. Because the
prebuilt object has not been reproduced from this source tree, its provenance
state remains `source-identified`, not reproducible. A final source-complete
release must replace it with a clean build from the pinned fork and repeat the
device rendering/input/clipboard test matrix.
