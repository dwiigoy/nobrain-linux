# Licensing and Source Availability

NoBrain Linux combines project-original integration code with an Android X
server, Android-native utilities, and a Void Linux userspace. A license name or
an upstream homepage alone is not proof that the exact object code in an APK
has complete corresponding source. This document separates those questions.

This is a technical compliance inventory, not legal advice.

## Project code

NoBrain's Android code and runtime scripts are distributed under GPL-3.0.
The complete license text is the repository-root `LICENSE`. The embedded
Termux:X11/XLorie fork remains GPL-3.0 and has its own preserved `LICENSE`.
The DWM fork retains its upstream MIT/X Consortium notice in `dwm/LICENSE`.

## Release artifact inventory

`third-party/android-binaries.lock` records the path, size, SHA-256 digest, and
component owner for every Android-side ELF object, PulseAudio module, bundled
websockify archive, pamixer executable, and rootfs archive in the Build 158
candidate.

`third-party/components.toml` records the license expression, source location,
version or commit, build recipe, and provenance status for each component.
`third-party/release-artifact.toml` binds those records to the candidate APK's
filename, byte size, SHA-256 digest, runtime build, and signing certificate.
Run:

```sh
python3 tools/audit-apk-binaries.py /path/to/nobrain-linux.apk
```

The audit fails on missing, unknown, duplicate, size-mismatched, or
hash-mismatched payloads. It deliberately does not inspect each executable
inside `rootfs.tar.gz`; those are tracked separately by
`rootfs/packages-build144.tsv`.

For a final source-complete gate, also require no unresolved provenance:

```sh
python3 tools/audit-apk-binaries.py --strict-provenance /path/to/nobrain-linux.apk
```

## Provenance states

- `verified-package`: the APK file is byte-identical to a retained package
  payload and its source recipe is pinned.
- `verified-public-asset`: the APK file is byte-identical to a named public
  release asset, with a pinned source/build recipe.
- `source-identified`: version and source are known, but a clean rebuild has
  not yet reproduced the release object.
- `unresolved`: the exact modified source/build inputs for the release object
  have not yet been demonstrated.

Only the first two states are strong binary provenance. A component being open
source does not turn an `unresolved` binary into a verified one.

## Current Build 158 assessment

Verified or substantially traced:

- Termux package payloads for ACL 2.3.2, attr 2.5.2, GNU libiconv 1.18,
  Android libselinux 14.0.0.11, PCRE2 10.47, BusyBox 1.37.0-3, and talloc
  2.4.3 are retained locally and byte-match the files in the APK. Their Termux
  package recipes are pinned in `third-party/components.toml`.
- PRoot is byte-identical to `libexec_proot.so` from Tiny Computer v1.1.0's
  public `jniLibs.zip`. The package recipe pins Tiny Computer's PRoot fork
  commit and source archive checksum. The executable reports PRoot 5.1.0;
  the package revision is 5.1.107-68.
- GNU tar identifies itself as 1.35 and is tied to the pinned Tiny Computer
  Termux recipe.
- pamixer is byte-identical to Void package `pamixer-1.6_2` in the Build 144
  rootfs.
- The repository contains the XLorie fork, its dependency lock, and NoBrain's
  source changes.

Not yet sufficient for a final corresponding-source claim:

- The PulseAudio bundle identifies itself as
  `pulseaudio 13.0-30-g88bf9-dirty`. It was copied from an installed Tiny
  Computer runtime. The upstream PulseAudio 13 source is known, but the exact
  dirty tree, Android patches, dependency versions, and build invocation that
  produced these bytes have not been recovered.
- `libexec_virgl_test_server.so` and `libepoxy.so` match public Tiny Computer
  artifacts and their build recipe is known, but the packaged
  `libvirglrenderer.so` does not match the checked public release archives.
- The packaged XLorie object uses a rendering-proven prebuilt plus a documented
  four-byte ARM64 guard. The source contains the semantic stale-client fix,
  but a clean source build has not reproduced and replaced the shipped object.
- The websockify archive identifies LGPL-3.0 in its source headers, but does
  not carry version metadata or its license file. Its exact upstream tag still
  needs to be established.
- The Build 144 package list and package database exist, but 88 of 426 package
  records do not contain license or source-revision metadata. The original
  Void base-image snapshot and a complete clean-room rootfs build procedure
  have not yet been pinned.

Therefore Build 158 must be described as **source-available with known
provenance gaps**, not source-complete or byte-for-byte reproducible.

## WPS Office

WPS Office is not included in the APK or repository. The optional installer
downloads a third-party proprietary package from a Pi-Apps-Coders release.
WPS and its trademarks belong to their respective owners and its own EULA
applies.

NoBrain has not established redistribution authority for that third-party
asset or whether removing WPS-bundled runtime libraries is permitted by its
EULA. Until the owner makes a release decision based on reliable permission
information, the installer is a separate unresolved distribution-policy item.
Do not describe WPS as part of NoBrain's open-source payload.

## 0.1.5 provenance status

Release 0.1.4 documented rather than hid the following gaps. Release 0.1.5
publishes more of the Build185 integration source, but these items still need
to close before any source-complete or reproducible-build claim:

1. replace or reproduce the unresolved PulseAudio and VirGL objects from
   pinned public source and retain all patches;
2. ship or link the complete corresponding source for every GPL object at the
   same place as the APK;
3. build and device-test XLorie from the pinned fork rather than relying on
   the prebuilt binary guard;
4. pin the Void base snapshot and publish the rootfs construction scripts;
5. resolve the WPS installer policy;
6. generate the lock from the final signed APK, run the audit, and ensure the
   release tag, Build number, APK hash, and source commit all agree.

### 0.1.5 / Build 185 status

Build185 publishes the Android camera bridge, standalone camera, portal helper,
media pipeline, and netlink compatibility source. The existing APK binary lock
still passes for all 87 tracked Android-side binary entries. The added media
overlay is separately identified by SHA-256 and a complete path manifest under
`rootfs/`, but its exact Void package snapshot and clean reconstruction script
remain incomplete. Build185 therefore keeps the same source-available,
non-reproducible qualification; it must not be described as source-complete or
byte-for-byte reproducible.
