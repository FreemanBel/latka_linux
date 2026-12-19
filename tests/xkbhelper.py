"""Tiny libxkbcommon (ctypes) helper: compile the layout, dump every key level, simulate typing."""
import ctypes
import ctypes.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
XKB_DIR = ROOT / 'pkg' / 'usr' / 'share' / 'X11' / 'xkb'        # contains symbols/latka

_lib = ctypes.CDLL(ctypes.util.find_library('xkbcommon') or 'libxkbcommon.so.0')
_P, _U32 = ctypes.c_void_p, ctypes.c_uint32
XKB_CONTEXT_NO_DEFAULT_INCLUDES = 1
_lib.xkb_context_new.restype = _P
_lib.xkb_context_new.argtypes = [ctypes.c_int]
_lib.xkb_context_include_path_append.argtypes = [_P, ctypes.c_char_p]
_lib.xkb_keymap_new_from_names.restype = _P
_lib.xkb_keymap_new_from_names.argtypes = [_P, _P, ctypes.c_int]
_lib.xkb_keymap_min_keycode.argtypes = [_P]
_lib.xkb_keymap_max_keycode.argtypes = [_P]
_lib.xkb_keymap_key_get_name.restype = ctypes.c_char_p
_lib.xkb_keymap_key_get_name.argtypes = [_P, _U32]
_lib.xkb_keymap_key_by_name.restype = _U32
_lib.xkb_keymap_key_by_name.argtypes = [_P, ctypes.c_char_p]
_lib.xkb_keymap_num_levels_for_key.argtypes = [_P, _U32, _U32]
_lib.xkb_keymap_key_get_syms_by_level.argtypes = [_P, _U32, _U32, _U32, ctypes.POINTER(ctypes.POINTER(_U32))]
_lib.xkb_keymap_key_get_syms_by_level.restype = ctypes.c_int
_lib.xkb_keysym_to_utf32.restype = _U32
_lib.xkb_keysym_to_utf32.argtypes = [_U32]
_lib.xkb_keysym_get_name.argtypes = [_U32, ctypes.c_char_p, ctypes.c_size_t]
_lib.xkb_state_new.restype = _P
_lib.xkb_state_new.argtypes = [_P]
_lib.xkb_state_update_key.argtypes = [_P, _U32, ctypes.c_int]
_lib.xkb_state_key_get_utf8.argtypes = [_P, _U32, ctypes.c_char_p, ctypes.c_size_t]


class _Names(ctypes.Structure):
    _fields_ = [(n, ctypes.c_char_p) for n in ('rules', 'model', 'layout', 'variant', 'options')]


class Keymap:
    def __init__(self, layout='latka', variant=None, extra_dir=XKB_DIR):
        # Do not enable the default include path: it starts with
        # /usr/share/X11/xkb, so an installed latka-xkb package would shadow
        # the repository copy.  Put the repository first and the system tree
        # second explicitly.
        self.ctx = _lib.xkb_context_new(XKB_CONTEXT_NO_DEFAULT_INCLUDES)
        _lib.xkb_context_include_path_append(self.ctx, str(extra_dir).encode())
        _lib.xkb_context_include_path_append(self.ctx, b'/usr/share/X11/xkb')
        names = _Names(b'evdev', b'pc105', layout.encode(), variant.encode() if variant else None, None)
        self.km = _lib.xkb_keymap_new_from_names(self.ctx, ctypes.byref(names), 0)
        if not self.km:
            raise RuntimeError('keymap compilation failed')
        self.keys = {}                      # key name -> [(keysym name, char), ...] per level
        for kc in range(_lib.xkb_keymap_min_keycode(self.km), _lib.xkb_keymap_max_keycode(self.km) + 1):
            name = _lib.xkb_keymap_key_get_name(self.km, kc)
            if not name:
                continue
            row = []
            for lv in range(_lib.xkb_keymap_num_levels_for_key(self.km, kc, 0)):
                p = ctypes.POINTER(_U32)()
                n = _lib.xkb_keymap_key_get_syms_by_level(self.km, kc, 0, lv, ctypes.byref(p))
                if n < 1:
                    row.append(('NoSymbol', ''))
                    continue
                buf = ctypes.create_string_buffer(64)
                _lib.xkb_keysym_get_name(p[0], buf, 64)
                u = _lib.xkb_keysym_to_utf32(p[0])
                row.append((buf.value.decode(), chr(u) if u else ''))
            self.keys[name.decode()] = (kc, row)

    def keycode(self, name):
        return self.keys[name][0]

    def where(self):
        """char -> [(key name, level 1..4)] for printable characters."""
        out = {}
        for key, (_, row) in self.keys.items():
            for lv, (_, ch) in enumerate(row, 1):
                if ch and ch.isprintable():
                    out.setdefault(ch, []).append((key, lv))
        return out

    def typist(self):
        return Typist(self)


class Typist:
    """Feed key events to a real xkb_state, like an X server / compositor would."""
    SHIFT_LEVELS, ALTGR_LEVELS = (2, 4), (3, 4)

    def __init__(self, keymap):
        self.k = keymap
        self.state = _lib.xkb_state_new(keymap.km)
        self.where = keymap.where()

    def _key(self, name, down):
        _lib.xkb_state_update_key(self.state, self.k.keycode(name), 1 if down else 0)

    def caps_lock(self):
        self._key('CAPS', True)
        self._key('CAPS', False)

    def press(self, key, level):
        mods = []
        if level in self.SHIFT_LEVELS:
            mods.append('LFSH')
        if level in self.ALTGR_LEVELS:
            mods.append('RALT')
        for m in mods:
            self._key(m, True)
        buf = ctypes.create_string_buffer(16)
        _lib.xkb_state_key_get_utf8(self.state, self.k.keycode(key), buf, 16)
        out = buf.value.decode()
        self._key(key, True)
        self._key(key, False)
        for m in reversed(mods):
            self._key(m, False)
        return out

    def slot_for(self, ch):
        """Cheapest (key, level) that produces ch: prefer fewer modifiers, skip the keypad."""
        slots = [s for s in self.where.get(ch, []) if not s[0].startswith('KP')]
        if not slots:
            raise KeyError(ch)
        return min(slots, key=lambda s: ((s[1] > 2) * 1 + (s[1] in (2, 4)) * 1, s[1]))

    def type(self, text):
        out = []
        for ch in text:
            key, level = self.slot_for(ch)
            out.append(self.press(key, level))
        return ''.join(out)

    def type_keys_unshifted(self, text):
        """Press the keys that produce each char at its *lowercase* slot (level 1 or 3), no Shift."""
        out = []
        for ch in text:
            key, level = self.slot_for(ch)
            out.append(self.press(key, 3 if level in (3, 4) else 1))
        return ''.join(out)
