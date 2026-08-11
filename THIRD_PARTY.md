# Third-Party Components

NoBrain Linux combines original integration code with existing free and open
source projects. Each component keeps its upstream license.

| Component | Use | Source | License |
| --- | --- | --- | --- |
| Termux:X11 / XLorie | Android-hosted X server | `native/termux-x11` | GPL-3.0-only |
| DWM 6.8 | Window manager | https://git.suckless.org/dwm/ | MIT/X Consortium |
| PRoot | Rootless Linux process environment | https://github.com/tiny-computer/proot-termux | GPL-2.0-or-later |
| Void Linux packages | ARM64 guest userspace | https://github.com/void-linux/void-packages | Per package |
| PulseAudio | Android/Linux audio bridge | https://gitlab.freedesktop.org/pulseaudio/pulseaudio | GPL-2.0-or-later and LGPL-2.1-or-later |
| PipeWire | Guest camera source and media graph | https://gitlab.freedesktop.org/pipewire/pipewire | MIT and LGPL-2.1-or-later |
| xdg-desktop-portal | Guest desktop media portal | https://github.com/flatpak/xdg-desktop-portal | LGPL-2.1-or-later |
| BusyBox | Android-side utility binary | https://busybox.net/ | GPL-2.0-only |
| VirGLRenderer | Optional graphics path | https://gitlab.freedesktop.org/virgl/virglrenderer | MIT |
| GNU tar | Rootfs archive extraction | https://www.gnu.org/software/tar/ | GPL-3.0-or-later |
| websockify | Local X11 WebSocket transport | https://github.com/novnc/websockify | LGPL-3.0-only |
| pamixer | Volume control | https://github.com/cdemoulins/pamixer | GPL-3.0-or-later |

This table is only a summary. Exact APK paths, versions, package/source
checksums, build recipes, and provenance status are maintained in
`third-party/android-binaries.lock` and `third-party/components.toml`. The
technical assessment and unresolved corresponding-source gaps are documented
in `docs/LICENSING.md`.

The complete package set present in the Build 144 rootfs is recorded in
`rootfs/packages-build144.txt`; its extended per-package licensing manifest is
`rootfs/packages-build144.tsv`. NoBrain does not relicense those packages.

The Microsoft-compatible fonts installed on the owner's development device are
not part of this repository or the public APK.

WPS Office is not bundled in the APK. Its optional installer downloads a
separate proprietary package governed by the vendor's terms; see the WPS
section in `docs/LICENSING.md`.
