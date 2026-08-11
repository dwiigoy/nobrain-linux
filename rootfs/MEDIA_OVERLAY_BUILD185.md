# Build185 media overlay

Build185 adds a versioned ARM64 guest overlay containing PipeWire,
WirePlumber, GStreamer camera support, libcamera, xdg-desktop-portal, the GTK
portal backend, Bubblewrap, FUSE helpers, and their runtime libraries.

The accepted compressed overlay is intentionally not stored in Git:

```text
Size: 10537040 bytes
SHA-256: 597412e5f35ee99a2ee7664886847a43e78dffcb75fe0ddb10778fd18f56004b
```

[`media-overlay-build185-files.txt`](media-overlay-build185-files.txt) records
all 856 archive paths. No owner home directory, account database, SSH key, or
private development note is present. NoBrain-specific portal sources live in
`runtime/`.

The overlay was assembled from Void Linux ARM64 runtime files, but its exact
per-package snapshot and clean construction script are not yet complete.
Accordingly, Build185 remains source-available with a documented provenance
gap and is not claimed to be byte-for-byte reproducible. Supply the verified
archive through `NOBRAIN_MEDIA_OVERLAY` when using the transitional assembler.
