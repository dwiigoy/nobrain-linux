# License Index

This directory is the human-readable index for licenses used by the release.
SPDX identifiers in `third-party/components.toml` are authoritative for the
component mapping.

Complete license/notice files preserved in this repository:

- GPL-3.0: `../LICENSE`
- Termux:X11/XLorie GPL-3.0: `../native/termux-x11/LICENSE`
- DWM MIT/X Consortium notice: `../dwm/LICENSE`
- GPL-2.0: `GPL-2.0.txt`
- LGPL-2.1: `LGPL-2.1.txt`
- LGPL-3.0: `LGPL-3.0.txt`

Other release components retain their upstream licenses:

| SPDX identifier | Components | Authoritative text |
| --- | --- | --- |
| GPL-2.0-only | BusyBox | `GPL-2.0.txt` |
| GPL-2.0-or-later | PRoot; parts of PulseAudio | `GPL-2.0.txt` |
| GPL-3.0-or-later | GNU tar; talloc; pamixer | `../LICENSE` |
| LGPL-2.1-or-later | ACL/attr libraries, libiconv, PulseAudio libraries, libltdl, libsndfile | `LGPL-2.1.txt` |
| LGPL-3.0-only | websockify | `LGPL-3.0.txt` |
| BSD-3-Clause | PCRE2 | https://github.com/PCRE2Project/pcre2/blob/pcre2-10.47/LICENCE.md |
| MIT | VirGLRenderer, libepoxy, json-c | See each pinned source in `third-party/components.toml` |
| LicenseRef-Public-Domain | Android libselinux | See the Android SELinux source and pinned Termux recipe |

This index does not replace copyright notices or corresponding-source
obligations. Exact artifact mapping and current provenance gaps are documented
in `docs/LICENSING.md`.
