# NoBrain netlink compatibility library

Chromium's WebRTC network discovery normally binds a `NETLINK_ROUTE` socket.
Android's application sandbox rejects that bind even though unicast route
queries remain usable. This small guest-side preload library supplies the link
enumeration Chromium needs without weakening the Android sandbox.

Build it inside the ARM64 glibc guest/toolchain used by the release:

```sh
cc -O2 -fPIC -shared \
  -Wl,--version-script=nobrain-netlink-compat.map \
  -o nobrain-netlink-compat.so nobrain-netlink-compat.c -ldl
```

The Build185 binary is an AArch64 glibc shared object with SHA-256
`e755b020846ddeb10622fcb8ce91aa03aa51e4470514cc635e68e56afce6175f`.
Pass it to the transitional assembler with `NOBRAIN_NETLINK_COMPAT`.
