# Latka XKB

A **Belarusian (Latka)** keyboard layout for X11 (XKB layout name `latka`,
indicator `BEL`) on a QWERTY keyboard.

It implements the `latka` column of
[Latka · Tablica transliteracyi](https://www.cmok.info/latka) — a
one-letter-per-sound Belarusian Latin alphabet. It is deliberately different
from official Łacinka, which uses digraphs and context-dependent spellings
(`je/ie`, `jo/io`, `ju/iu`, `ja/ia`); see the table below.

Tested on Linux Mint 21+ (Cinnamon, X11). Other Debian/Ubuntu-based X11
desktops should work but are not tested. Wayland is not supported.

## Transliteration table

The left and right halves only mirror the printed two-column table; it is one
table.

| Cyrillic | Łacinka ofic. | Latka | Cyrillic | Łacinka ofic. | Latka |
|---|---|---|---|---|---|
| а | A | A | п | P | P |
| б | B | B | р | R | R |
| в | V | V | с, сь | S, Ś | S, Ś |
| г | H | G | т | T | T |
| ґ | G | Ğ | у | U | U |
| д | D | D | ў | Ŭ | Ŭ |
| е | JE, IE | Ē | ф | F | F |
| ё | JO, IO | Ō | х | CH | H |
| ж | Ž | Ž | ц, ць | C, Ć | C, Ć |
| з, зь | Z, Ź | Z, Ź | ч | Č | Č |
| і | I | I | ш | Š | Š |
| й | J | Ĭ | ы | Y | Y |
| к | K | K | ь | ʹ | ʹ |
| л, ль | L, Ĺ | L, Ĺ | э | E | E |
| м | M | M | ю | JU, IU | Ū |
| н, нь | N, Ń | N, Ń | я | JA, IA | Ā |
| о | O | O | ’ | - | - |

Notes:

- `г → G`, `ґ → Ğ`, `х → H` and `й → Ĭ` differ from official Łacinka.
- `е`, `ё`, `ю`, `я` are always the single letters `Ē`, `Ō`, `Ū`, `Ā`.
- `ь` is typed as U+02B9 MODIFIER LETTER PRIME (`ʹ`), not as an apostrophe.
- The Cyrillic apostrophe (`’`) is written as `-` and lives on the ordinary
  minus/hyphen key.

## Keyboard layout

QWERTY-compatible. Shift gives the uppercase letter; AltGr is the right Alt
key. These keys differ from US QWERTY:

| Key | Level 1 | Shift | AltGr | Shift+AltGr |
|---|---|---|---|---|
| Q | ĭ (й) | Ĭ | q | Q |
| W | ŭ (ў) | Ŭ | w | W |
| E | ē (е) | Ē | e (э) | E |
| J | ā (я) | Ā | j | J |
| X | č (ч) | Č | x | X |
| S | s | S | ś (сь) | Ś |
| Z | z | Z | ź (зь) | Ź |
| C | c | C | ć (ць) | Ć |
| N | n | N | ń (нь) | Ń |
| L | l | L | ĺ (ль) | Ĺ |
| U | u | U | ū (ю) | Ū |
| O | o | O | ō (ё) | Ō |
| G | g (г) | G | ğ (ґ) | Ğ |
| V | v | V | č (ч, duplicate of X) | Č |
| [ | [ | { | š (ш) | Š |
| ] | ] | } | č (ч, duplicate of X) | Č |
| ; | ; | : | ž (ж) | Ž |
| ' | ' | " | ʹ (ь, U+02B9) | ʹ |
| , | , | < | « | „ |
| . | . | > | » | “ |
| - | - | _ | — | – |

Cyrillic → key. Shift gives the capital letter; AltGr is the right Alt key.

| Cyrillic | Key | Cyrillic | Key | Cyrillic | Key |
|:---:|:---:|:---:|:---:|:---:|:---:|
| а | a | б | b | в | v |
| г | g | ґ | AltGr+G | д | d |
| е | E * | ё | AltGr+O | ж | AltGr+; |
| з | z | зь | AltGr+Z | і | i |
| й | Q * | к | k | л | l |
| ль | AltGr+L | м | m | н | n |
| нь | AltGr+N | о | o | п | p |
| р | r | с | s | сь | AltGr+S |
| т | t | у | u | ў | W * |
| ф | f | х | h | ц | c |
| ць | AltGr+C | ч | X * | ш | AltGr+[ |
| ы | y | ь | AltGr+' | э | AltGr+E |
| ю | AltGr+U | я | J * | ’ | - |

`*` — single keypress: `Q=Ĭ`, `W=Ŭ`, `E=Ē`, `J=Ā`, `X=Č`; plain
`q w e j x` are on AltGr.

### Caps Lock

On letter keys Caps Lock selects the uppercase level. On the punctuation keys
that carry letters (`[`, `]`, `;`, `'`) the XKB type is `FOUR_LEVEL`: Caps
Lock does not switch the level itself, but clients still capitalise the
letter, so `Caps Lock + AltGr+[` gives `Š`.

### AltGr

The layout enables `level3(ralt_switch)`: AltGr is the right Alt key. If your
keyboard has no right Alt, choose another level-3 key, for example:

    setxkbmap -layout latka -option lv3:menu_switch

The same options can be passed through `latka-enable`.

## Install

Requirements: `xkb-data >= 2.33`, `x11-xkb-utils` (for `setxkbmap`) and
`python3` (for `latka-register`).

From a release (download the `.deb` from
[GitHub Releases](https://github.com/FreemanBel/latka_linux/releases)):

    sudo apt install ./latka-xkb_<version>_all.deb

From source:

    git clone https://github.com/FreemanBel/latka_linux.git
    cd latka_linux
    ./build.sh
    sudo apt install ./latka-xkb_<version>_all.deb

Then open **System Settings → Keyboard → Layouts → +** and add
**Belarusian (Latka)**. To test in the current X11 session without changing
the desktop settings:

    latka-enable

To remove:

    sudo apt remove latka-xkb

## Registry

The package adds the layout to `evdev.xml` / `evdev.lst` (Cinnamon, GNOME, KDE,
…) and `base.xml` / `base.lst` (localectl, installers) in
`/usr/share/X11/xkb/rules`. These files belong to `xkb-data`, so the package
watches them with a dpkg trigger and re-adds its entry after an `xkb-data`
update. Manual control:

    sudo latka-register add
    sudo latka-register remove

`add` is idempotent and `remove` restores the registry files byte for byte
(for the LF files shipped by `xkb-data`) to their state before registration.
Editing files owned by `xkb-data` is a deliberate trade-off; the clean
long-term solution is to ship the layout in `xkb-data` upstream.

## Known limitations

- `Ctrl+Q/W/E/X/J` deliver `Ĭ/Ŭ/Ē/Č/Ā` keysyms. Programs that match shortcuts
  by keysym may not react to `Ctrl+X`, `Ctrl+W`, readline's `Ctrl+E` and so
  on. Test your terminal, browser and editor; if needed, keep a US layout in
  the layout list for shortcut-heavy work.
- Wayland is untested; the package targets X11. `latka-enable` refuses to run
  in a Wayland session.
- The soft sign is U+02B9 MODIFIER LETTER PRIME (`ʹ`). To use another
  character, change `U02B9` in `symbols/latka` (one line, `<AC11>`).

## Build and test

See [BUILD.md](BUILD.md). The short version:

    ./run-tests.sh
    ./build.sh

Tests need Python 3, `libxkbcommon0` and `xkb-data`; `xmllint` is optional and
enables the DTD check. They compile the repository copy of
`pkg/usr/share/X11/xkb/symbols/latka`, not an installed one.

## License

MIT — see [LICENSE](LICENSE). The transliteration table follows
*Latka · Tablica transliteracyi*: <https://www.cmok.info/latka>.
