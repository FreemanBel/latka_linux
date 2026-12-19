"""latka-register tests against copies of the real xkb-data registry files."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'pkg' / 'usr' / 'sbin' / 'latka-register'
SYSTEM_RULES = Path('/usr/share/X11/xkb/rules')
FILES = ('evdev.xml', 'evdev.lst', 'base.xml', 'base.lst')

# The test host may have latka-xkb installed, so the system registry files can
# already contain our block / lst line.  Strip them before taking the baseline;
# the tests then start from the same state on every machine.
XML_LATKA_BLOCK_RE = re.compile(
    rb'^[ \t]*<!-- BEGIN latka-xkb layout -->.*?<!-- END latka-xkb layout -->[ \t]*(?:\r?\n|$)',
    re.DOTALL | re.MULTILINE)
LST_LATKA_LINE_RE = re.compile(
    rb'^[ \t]*latka[ \t]+Belarusian(?: Latin)? \(Latka\)[ \t\r]*(?:\r?\n|$)',
    re.MULTILINE)


@unittest.skipUnless((SYSTEM_RULES / 'evdev.xml').is_file(), 'xkb-data is not installed')
class RegisterTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='latka-reg-'))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.rules = self.tmp / 'rules'
        self.rules.mkdir()
        for f in FILES + ('xkb.dtd',):
            if (SYSTEM_RULES / f).is_file():
                shutil.copy(SYSTEM_RULES / f, self.rules / f)
        for f in FILES:
            path = self.rules / f
            if not path.is_file():
                continue
            data = path.read_bytes()
            pattern = XML_LATKA_BLOCK_RE if f.endswith('.xml') else LST_LATKA_LINE_RE
            cleaned = pattern.sub(b'', data)
            if cleaned != data:
                path.write_bytes(cleaned)
        self.orig = {f: (self.rules / f).read_bytes() for f in FILES if (self.rules / f).exists()}

    def run_reg(self, action, check=True):
        r = subprocess.run([sys.executable, '-I', '-B', str(SCRIPT), '--rules-dir', str(self.rules), action],
                           capture_output=True, text=True)
        if check:
            self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def snapshot(self):
        return {f: (self.rules / f).read_bytes() for f in self.orig}

    def test_add_places_entries_correctly(self):
        self.run_reg('add')
        for rs in ('evdev', 'base'):
            xml = (self.rules / f'{rs}.xml').read_text(encoding='utf-8')
            self.assertEqual(xml.count('<name>latka</name>'), 1)
            lines = (self.rules / f'{rs}.lst').read_text(encoding='utf-8').split('\n')
            i = lines.index('! layout')
            j = next(n for n in range(i + 1, len(lines)) if not lines[n].strip())
            self.assertEqual([l for l in lines[i:j] if l.split()[:1] == ['latka']],
                             ['  latka           Belarusian (Latka)'])
            self.assertEqual(lines[j + 1], '! variant', 'blank separator before "! variant" must survive')
            self.assertEqual(lines[j - 1].split()[0], 'latka')   # last entry of the layout section

    @unittest.skipUnless(shutil.which('xmllint'), 'xmllint missing')
    def test_registry_stays_dtd_valid(self):
        self.run_reg('add')
        for rs in ('evdev', 'base'):
            r = subprocess.run(['xmllint', '--noout', '--dtdvalid', str(self.rules / 'xkb.dtd'),
                                str(self.rules / f'{rs}.xml')], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)

    def test_add_is_idempotent(self):
        self.run_reg('add')
        once = self.snapshot()
        self.run_reg('add')
        self.assertEqual(self.snapshot(), once)

    def test_remove_restores_originals_byte_for_byte(self):
        self.run_reg('add')
        self.run_reg('remove')
        self.assertEqual(self.snapshot(), self.orig)
        self.run_reg('remove')                       # removing twice is harmless
        self.assertEqual(self.snapshot(), self.orig)

    def test_xkb_data_upgrade_then_trigger(self):
        self.run_reg('add')
        for f, data in self.orig.items():            # xkb-data replaces the files
            (self.rules / f).write_bytes(data)
        self.run_reg('add')                          # what postinst does on "triggered"
        self.assertIn('latka', (self.rules / 'evdev.lst').read_text(encoding='utf-8'))
        self.assertEqual((self.rules / 'evdev.xml').read_text(encoding='utf-8').count('BEGIN latka-xkb'), 1)

    def test_migrates_entries_written_by_0_1_x(self):
        lst0 = (self.rules / 'evdev.lst').read_text(encoding='utf-8')
        # state 1 (after the first 0.1.x "add"): entry misplaced after the blank line
        # state 2 (after further adds): entry inside the section, blank line eaten
        legacy = {
            'misplaced': lst0.replace('\n! variant', '\n  latka           Belarusian Latin (Latka)\n\n! variant', 1),
            'blank-eaten': lst0.replace('\n\n! variant', '\n  latka           Belarusian Latin (Latka)\n\n! variant', 1),
        }
        for name, lst in legacy.items():
            with self.subTest(name):
                (self.rules / 'evdev.lst').write_text(lst, encoding='utf-8')
                self.run_reg('add')
                text = (self.rules / 'evdev.lst').read_text(encoding='utf-8')
                self.assertEqual(text.count('latka'), 1)
                self.assertIn('Belarusian (Latka)', text)
                self.run_reg('remove')
                self.assertEqual((self.rules / 'evdev.lst').read_bytes(), self.orig['evdev.lst'])

    def test_refuses_foreign_layout_in_lst(self):
        for f in ('base.xml', 'base.lst'):
            (self.rules / f).unlink()
        path = self.rules / 'evdev.lst'
        lst = path.read_text(encoding='utf-8')
        foreign = '  latka           Foreign layout (not ours)'
        self.assertIn('\n! layout\n', lst)
        path.write_text(lst.replace('\n! layout\n', f'\n! layout\n{foreign}\n', 1), encoding='utf-8')
        before = path.read_bytes()
        r = self.run_reg('add', check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('not ours', r.stderr)
        self.assertEqual(path.read_bytes(), before)
        self.run_reg('remove')
        self.assertIn(foreign, path.read_text(encoding='utf-8'))

    def test_crlf_files_survive_add_and_remove(self):
        crlf = {}
        for f in FILES:
            path = self.rules / f
            if not path.is_file():
                continue
            data = path.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
            path.write_bytes(data)
            crlf[f] = data
        self.run_reg('add')
        for f in crlf:
            data = (self.rules / f).read_bytes()
            self.assertNotIn(b'\n', data.replace(b'\r\n', b''), f'{f}: mixed line endings')
        self.assertIn(b'BEGIN latka-xkb', (self.rules / 'evdev.xml').read_bytes())
        self.assertIn(b'Belarusian (Latka)', (self.rules / 'evdev.lst').read_bytes())
        self.run_reg('remove')
        self.assertEqual({f: (self.rules / f).read_bytes() for f in crlf}, crlf)

    def test_refuses_foreign_layout_named_latka(self):
        xml = (self.rules / 'evdev.xml').read_text(encoding='utf-8')
        foreign = '<layout><configItem><name>latka</name></configItem></layout>\n  </layoutList>'
        (self.rules / 'evdev.xml').write_text(xml.replace('</layoutList>', foreign, 1), encoding='utf-8')
        before = (self.rules / 'evdev.xml').read_bytes(), (self.rules / 'evdev.lst').read_bytes()
        r = self.run_reg('add', check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('not ours', r.stderr)
        after = (self.rules / 'evdev.xml').read_bytes(), (self.rules / 'evdev.lst').read_bytes()
        self.assertEqual(after, before, 'the foreign evdev registry must stay untouched')

    def test_corrupt_registry_is_reported_without_traceback(self):
        (self.rules / 'evdev.xml').write_text('<xkbConfigRegistry><broken>', encoding='utf-8')
        r = self.run_reg('add', check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn('Traceback', r.stderr)

    def test_symlinked_registry_file_stays_a_symlink(self):
        real = self.tmp / 'real.xml'
        shutil.move(self.rules / 'evdev.xml', real)
        os.symlink(real, self.rules / 'evdev.xml')
        self.run_reg('add')
        self.assertTrue((self.rules / 'evdev.xml').is_symlink())
        self.assertIn('latka', real.read_text(encoding='utf-8'))

    def test_missing_base_files_are_fine(self):
        for f in ('base.xml', 'base.lst'):
            (self.rules / f).unlink()
        self.run_reg('add')
        self.assertIn('latka', (self.rules / 'evdev.xml').read_text(encoding='utf-8'))

    def test_file_mode_is_preserved(self):
        os.chmod(self.rules / 'evdev.xml', 0o644)
        self.run_reg('add')
        self.assertEqual((self.rules / 'evdev.xml').stat().st_mode & 0o777, 0o644)


if __name__ == '__main__':
    unittest.main()
