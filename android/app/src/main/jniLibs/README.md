# Android native payload

The public repository does not commit generated/prebuilt `.so` files. The
release builder stages ARM64 files under:

```text
android/app/src/main/jniLibs/arm64-v8a/
```

The exact filenames, sizes, hashes, and component mapping for Build 158 are in
`../../../../../third-party/android-binaries.lock`. Component versions,
licenses, source URLs, recipes, and provenance states are in
`../../../../../third-party/components.toml`.

Validate a candidate before signing or publishing:

```sh
python3 tools/audit-apk-binaries.py /path/to/candidate.apk
```

Do not populate this directory from an arbitrary APK. A binary is acceptable
only when its hash appears in the release lock and its component entry has an
adequate source/provenance record. `unresolved` components remain release
blockers even if their license family is known.

Build 158 is ARM64-only. Its native payload includes XLorie, PRoot and loaders,
GNU tar, BusyBox, PulseAudio, VirGLRenderer/libepoxy, and Android support
libraries. See `docs/LICENSING.md` for the current source-availability
assessment.
