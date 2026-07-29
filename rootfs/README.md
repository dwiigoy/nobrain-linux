# Rootfs

The compressed Build 144 rootfs is approximately 583 MB and is distributed
inside the release APK, not in Git.

`packages-build144.txt` records the exact installed package versions.
`packages-build144.tsv` is the licensing/provenance manifest generated from the
same XBPS package database. It adds architecture, repository, declared license,
Void source revision, and package-file SHA-256 metadata when XBPS recorded
those fields.

Regenerate the TSV from the retained staging rootfs:

```sh
python3 tools/generate-rootfs-manifest.py \
  /path/to/rootfs/var/db/xbps/pkgdb-0.38.plist \
  rootfs/packages-build144.tsv
```

The rootfs is Void Linux ARM64 and is executed through PRoot against the
Android host kernel. The manifest identifies installed packages; it does not
yet reproduce the base image or replace corresponding source for packages
whose licenses require it. In the retained Build 144 database, 88 of 426
package records omit both license and source-revision metadata; those records
must be resolved against the matching Void package snapshot. See
`docs/LICENSING.md`.

Do not add user home data, browser profiles, SSH private keys, Microsoft fonts,
generated reports, package caches, or development credentials to a public
rootfs archive.
