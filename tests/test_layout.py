"""Layout tests: table coverage, uniqueness, Caps Lock, typing simulation.  Run: python3 -m unittest discover -s tests -v"""
import unittest

import xkbhelper as xh

# Latka column of the official table (lower case), by Cyrillic source letter.
LATKA = {
    'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'ґ': 'ğ', 'д': 'd', 'е': 'ē', 'ё': 'ō', 'ж': 'ž', 'з': 'z',
    'зь': 'ź', 'і': 'i', 'й': 'ĭ', 'к': 'k', 'л': 'l', 'ль': 'ĺ', 'м': 'm', 'н': 'n', 'нь': 'ń', 'о': 'o',
    'п': 'p', 'р': 'r', 'с': 's', 'сь': 'ś', 'т': 't', 'у': 'u', 'ў': 'ŭ', 'ф': 'f', 'х': 'h', 'ц': 'c',
    'ць': 'ć', 'ч': 'č', 'ш': 'š', 'ы': 'y', 'ь': '\u02b9', 'э': 'e', 'ю': 'ū', 'я': 'ā', "'": '-',
}
SOFT = {'з', 'л', 'н', 'с', 'ц'}


def to_latka(cyr):
    """Transliterate Cyrillic -> Latka with the table above (z/l/n/s/c + soft sign = acute letter)."""
    out, i = [], 0
    while i < len(cyr):
        ch = cyr[i]
        low = ch.lower()
        if low in SOFT and cyr[i + 1:i + 2].lower() == 'ь':
            lat, i = LATKA[low + 'ь'], i + 2
        elif low in "'’ʼ":
            lat, i = '-', i + 1
        elif low in LATKA:
            lat, i = LATKA[low], i + 1
        else:
            out.append(ch)
            i += 1
            continue
        out.append(lat.upper() if ch != low and lat != '\u02b9' else lat)
    return ''.join(out)


class LayoutTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.km = xh.Keymap('latka')
        cls.where = cls.km.where()

    def test_every_table_letter_is_reachable_in_both_cases(self):
        for cyr, lat in LATKA.items():
            for ch in {lat, lat.upper()}:
                self.assertIn(ch, self.where, f'{cyr} -> {ch!r} (U+{ord(ch):04X}) cannot be typed')

    def test_no_letter_is_typed_by_two_different_keys(self):
        for cyr, lat in LATKA.items():
            if lat in '-\u02b9' or lat == 'č':       # Č is duplicated on purpose (X, AltGr+V, AltGr+])
                continue
            for ch in {lat, lat.upper()}:
                keys = {k for k, _ in self.where[ch] if not k.startswith('KP')}
                self.assertEqual(len(keys), 1, f'{ch!r} is on several keys: {sorted(keys)}')

    def test_c_caron_duplicates_are_exactly_the_intended_ones(self):
        keys = {k for k, _ in self.where['č'] if not k.startswith('KP')}
        self.assertEqual(keys, {'AB02', 'AB04', 'AD12'})

    def test_soft_sign_modifier_letter_is_u02b9(self):
        self.assertEqual(self.km.keys['AC11'][1][2], ('U02B9', '\u02b9'))

    def test_no_dead_keys_and_no_stray_symbols(self):
        for key, (_, row) in self.km.keys.items():
            for name, _ in row:
                self.assertFalse(name.startswith('dead_'), f'{key}: {name}')
        # nothing inherited from the "latin" file
        for ch in 'æðþøßŧħĸłµ←→¶®':
            self.assertNotIn(ch, self.where)

    def test_ascii_levels_1_2_match_us_layout(self):
        us = xh.Keymap('us')
        ours = self.km.keys
        changed = {'AD01', 'AD02', 'AD03', 'AC07', 'AB02', 'AC10'}              # the five single-key letters
        for key, (_, row) in us.keys.items():
            if key in changed or key not in ours or not key.startswith(('A', 'TLDE', 'BKSL')):
                continue
            self.assertEqual([c for _, c in row[:2]], [c for _, c in ours[key][1][:2]], key)

    def test_typing_text(self):
        samples = [
            "Беларуская мова: гэта ўсё, што ёсць у нас. Ґанак і ґрунт.",
            "Пяць дзён, восень, сталь; зьзяць, ісьці — цёплая ўлетку хата.",
            "Аб'ява, п'еса, ВЫШЭЙШЫ ЎЗРОВЕНЬ, ЖЫЦЬЁ, ЧЫТАЦЬ, ШЧАСЦЕ, ЮРЫ, ЯНКА.",
            "Ёсць ь адзін; мадэль, ёлка, Ёлка, ЭХА, эхо.",
        ]
        for cyr in samples:
            expected = to_latka(cyr)
            typed = self.km.typist().type(expected)
            self.assertEqual(typed, expected, f'\nsource: {cyr}')

    def test_caps_lock_capitalises_every_letter(self):
        word = 'ŠŽĆŃĹŪŌĞĬŬĒĀČŚŹ'          # incl. Ś Ź, which live on punctuation keys
        t = self.km.typist()
        t.caps_lock()
        self.assertEqual(t.type_keys_unshifted(word.lower()), word)

    def test_shift_gives_capitals_for_everything(self):
        t = self.km.typist()
        text = 'ŚŹĆŃĹŠŽŌŪĞĬŬĒĀČ'
        self.assertEqual(t.type(text), text)


if __name__ == '__main__':
    unittest.main()
