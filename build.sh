#!/bin/sh
# Build latka-xkb_<version>_all.deb from ./pkg with lintian-friendly metadata:
# 0755/0644 permissions, root:root ownership, compressed changelog, md5sums,
# Installed-Size, no Python bytecode, reproducible timestamps.
#
#   ./build.sh [output-dir]
set -eu
cd "$(dirname "$0")"
OUT=${1:-.}
VERSION=$(sed -n 's/^Version: //p' pkg/DEBIAN/control)
STAGE=$(mktemp -d)
trap 'rm -rf "$STAGE"' EXIT

cp -a pkg/. "$STAGE/"
find "$STAGE" -name __pycache__ -prune -exec rm -rf {} +
gzip -9n "$STAGE/usr/share/doc/latka-xkb/changelog"
if [ -d "$STAGE/usr/share/man" ]; then
    find "$STAGE/usr/share/man" -type f ! -name '*.gz' -exec gzip -9n {} +
fi

find "$STAGE" -type d -exec chmod 0755 {} +
find "$STAGE" -type f -exec chmod 0644 {} +
chmod 0755 "$STAGE"/usr/bin/* "$STAGE"/usr/sbin/* \
      "$STAGE"/DEBIAN/preinst "$STAGE"/DEBIAN/postinst "$STAGE"/DEBIAN/prerm

( cd "$STAGE" && find usr -type f -print0 | sort -z | xargs -0 md5sum > DEBIAN/md5sums )
SIZE=$(du -sk --exclude=DEBIAN "$STAGE" | cut -f1)
sed -i "/^Installed-Size:/d; /^Architecture:/a Installed-Size: $SIZE" "$STAGE/DEBIAN/control"

# Reproducible: timestamps come from the newest changelog entry.
SOURCE_DATE_EPOCH=$(date -u -d "$(sed -n 's/^ -- .*>  //p' pkg/usr/share/doc/latka-xkb/changelog | head -1)" +%s)
export SOURCE_DATE_EPOCH
find "$STAGE" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +

DEB="$OUT/latka-xkb_${VERSION}_all.deb"
dpkg-deb --root-owner-group -Zxz --build "$STAGE" "$DEB" >/dev/null

# Sanity checks on the result.
if dpkg-deb -c "$DEB" | grep -E '__pycache__|\.pyc'; then echo "build.sh: bytecode in package" >&2; exit 1; fi
if dpkg-deb -c "$DEB" | awk '$1 ~ /^d/ && $1 != "drwxr-xr-x" {bad=1} END{exit !bad}'; then
    echo "build.sh: non-0755 directory in package" >&2; exit 1
fi
echo "$DEB"
