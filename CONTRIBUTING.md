# Contributing

## Before you send a change

Run the test suite:

    ./run-tests.sh

It compiles the layout with libxkbcommon and exercises `latka-register` against
copies of the system `xkb-data` registry files. `./build.sh` must also produce
a package without warnings from its built-in sanity checks.

## Bug reports

Please include:

- distribution and version (for example, Linux Mint 22);
- desktop environment and session type (X11 or Wayland);
- `xkb-data` version (`dpkg-query -W xkb-data`);
- the output of `setxkbmap -print`;
- what you typed, what appeared, and what you expected;
- the output of `./run-tests.sh`, if it fails.

## Layout changes

The source of truth is the `latka` column of *Latka · Tablica transliteracyi*
(<https://www.cmok.info/latka>). If you change a mapping:

1. update `pkg/usr/share/X11/xkb/symbols/latka`;
2. update the table in `tests/test_layout.py` (and the README table);
3. add or adjust a test that shows the new behaviour;
4. keep the ASCII levels 1–2 of unchanged keys identical to `us(basic)`.

## Artifacts and releases

Do not commit `.deb` files, `.sha256` files, source archives or `__pycache__`.
Releases are published as GitHub Releases; see `BUILD.md` for the build and
test commands.
