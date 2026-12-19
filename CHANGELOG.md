# Latka XKB 0.2.3

- No layout changes.
- Packaging: native `changelog.gz`, no empty `postrm`, `latka-register` called
  via `PATH` in maintainer scripts, no `Vcs-*` fields in the binary control.
- Man pages for `latka-enable` and `latka-register`.
- CI: `lintian --fail-on error`.
- README: Cyrillic key map as a table, link to the transliteration source.

# Latka XKB 0.2.2

- README: complete transliteration table (Latka vs official Łacinka), full
  keyboard table, install/uninstall/AltGr/Caps Lock notes, attribution.
- `latka-register`: preserve CRLF line endings, fsync the directory after
  atomic replace, and never touch foreign layouts named `latka` in `.lst`.
- Tests: compile the repository `symbols/latka` even when the package is
  installed; normalise the system registry copies so tests pass regardless of
  installation state; add CRLF and foreign-entry tests.
- Repository: `LICENSE` (MIT), `CONTRIBUTING.md`, GitHub Actions workflow,
  `.gitignore` and `.gitattributes`; build/test dependencies in `BUILD.md`.

# Latka XKB 0.2.1

- Layout moves of 0.2.0 reverted at the author's request: Š on AltGr+[, Ž on
  AltGr+;, Ś on AltGr+S, Ź on AltGr+Z; the duplicate Č on AltGr+V and AltGr+]
  stays. The soft sign, `us(basic)` base, typography and all other 0.2.0
  fixes are kept.

# Latka XKB 0.2.0 (see 0.2.1 for the final Š/Ž/Ś/Ź positions)

Layout (`symbols/latka`)
- Add the soft sign ь -> ʹ (U+02B9) on AltGr+' : the one letter of the table that could not be typed at all.
- Č was typed by three keys (X, AltGr+V, AltGr+]); the two extra ones are gone.
- Š and Ž moved to AltGr+S / AltGr+Z (left hand, mnemonic, next to Č on X);
  the rare Ś and Ź took their former neighbours' place on AltGr+[ / AltGr+].
- Base is `us(basic)` instead of `latin`: no dead keys, no ß/ø/þ/arrows, and
  the result no longer depends on the xkb-data version's `latin` file.
- Explicit key types (FOUR_LEVEL_ALPHABETIC / FOUR_LEVEL).
- Typography block: « » „ “ — –.

`latka-register`
- evdev.lst: the entry was inserted after the blank line that ends the layout
  section (outside it) until a second `add` moved it; `remove` deleted the
  blank separator. Now inserted at the end of the section; add is idempotent;
  remove restores the original bytes.
- Also registers in base.xml / base.lst; follows symlinks; fsync before replace.
- Reads legacy 0.1.x entries and migrates them.

Packaging
- No stray `__pycache__/*.pyc`; changelog compressed; md5sums; directory
  modes 0755 (they were 2755); Section x11; Homepage.
- postinst/prerm no longer fail the dpkg run when the registry cannot be edited.
- dpkg triggers also watch base.xml / base.lst.
- `build.sh`, `run-tests.sh`, tests.

# Latka XKB 0.1.3

- Use ISO 639-2 code `bel` for the short keyboard indicator (`BEL`).
- Set the XKB group name to `Belarusian (Latka)`.
- Update an existing marked XML registration block when upgrading.
- Update the `evdev.lst` label in place.
