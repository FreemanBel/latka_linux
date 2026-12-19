# Build and test

Target: Linux Mint 21+ Cinnamon / X11, xkb-data >= 2.33.

    ./build.sh [output-dir]   # writes latka-xkb_<version>_all.deb
    ./run-tests.sh            # layout tests (libxkbcommon) + registry tests (xkb-data)

`build.sh` copies `pkg/` to a staging directory, fixes permissions, gzips the
changelog and man pages, adds `md5sums` and `Installed-Size` and calls
`dpkg-deb`. Never build inside `pkg/` and never run `latka-register` from
there with a plain `python3`: that creates `__pycache__` which then ends up in
the package.

Build dependencies: a POSIX shell, coreutils (`du`, `md5sum`, `date`, `touch`),
`gzip`, `sed`, `find`, `dpkg-deb` (package `dpkg`) and `xz` (for `-Zxz`).
The resulting `.deb`, `.sha256` files and source archives are build artifacts
and are not committed; attach them to GitHub Releases instead.

Tests need Python 3, libxkbcommon (`libxkbcommon0`) and `xkb-data`; `xmllint`
(package `libxml2-utils`) is optional and enables the DTD check. The layout
tests compile the repository copy of `pkg/usr/share/X11/xkb/symbols/latka`
directly, so an installed `latka-xkb` package does not shadow it. The registry
tests copy and normalise the system `xkb-data` rule files, so they pass both
with and without `latka-xkb` installed; they are skipped when `xkb-data` is
absent. No installation is required.
