#!/bin/bash
# Create the source tarball for OBS from the current git HEAD and update
# the versions in the spec files of an OBS package checkout.
#
# Usage: dist/opensuse/make-obs-tarball.sh <path to osc checkout> [<more checkouts>...]
set -e

cd "$(git rev-parse --show-toplevel)"
base=$(sed -n 's/^set(MEDIAWRITER_\(MAJOR\|MINOR\|MICRO\)_VERSION "\([0-9]*\)")/\2/p' CMakeLists.txt | paste -sd.)
version="$base+git$(git log -1 --format=%cd --date=format:%Y%m%d).$(git rev-parse --short HEAD)"

for dir in "$@"; do
    rm -f "$dir"/MediaWriter-*.tar.xz
    git archive --format=tar --prefix="MediaWriter-$version/" HEAD | xz -9 > "$dir/MediaWriter-$version.tar.xz"
    for spec in "$dir"/*.spec; do
        [ -e "$spec" ] || continue
        sed -i "s/^\(Version:\s*\).*/\1$version/" "$spec"
    done
    if [ -e "$dir/flatpak.yaml" ]; then
        # OBS only accepts digits and dots in the flatpak BuildVersion
        sha=$(sha256sum "$dir/MediaWriter-$version.tar.xz" | cut -d' ' -f1)
        sed -i -e "s/^#!BuildVersion: .*/#!BuildVersion: $base.$(git log -1 --format=%cd --date=format:%Y%m%d)/" \
            -e "/url: MediaWriter-/{s/MediaWriter-.*\.tar\.xz/MediaWriter-$version.tar.xz/;n;s/sha256: .*/sha256: '$sha'/}" \
            "$dir/flatpak.yaml"
    fi
    if [ -d "$dir/.osc" ]; then
        (cd "$dir" && osc addremove >/dev/null)
    fi
    echo "$dir: MediaWriter-$version.tar.xz"
done
