import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('package_volume', ROOT / 'scripts/package-volume-experiment.py')
package = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(package)


class ChoiceTests(unittest.TestCase):
    def test_key_choices_and_cancel_before_boot(self):
        choice = (ROOT / 'installer/volume/choice.sh').read_text()
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'variants/none').mkdir(parents=True)
            (folder / 'variants/none/Image').write_text('none')
            for root, kcal, expect, is_none in [
                ('KEY_VOLUMEUP DOWN', 'KEY_VOLUMEDOWN DOWN', 0, False),
                ('KEY_VOLUMEDOWN DOWN', 'KEY_VOLUMEUP DOWN', 0, True),
                ('', 'KEY_VOLUMEUP DOWN', 1, False),
                ('KEY_VOLUMEUP DOWN', '', 1, False),
                ('KEY_VOLUMEUP UP', 'KEY_VOLUMEUP DOWN', 1, False),
            ]:
                (folder / 'Image').write_text('ksu')
                (folder / 'counter').write_text('0')
                driver = '''
AKHOME=$1; root_event=$2; kcal_event=$3
ui_print() { :; }
abort() { exit 1; }
getevent() {
  n=$(cat "$AKHOME/counter"); echo $((n + 1)) > "$AKHOME/counter"
  if [ "$n" = 0 ]; then printf '%s\\n' "$root_event"; else printf '%s\\n' "$kcal_event"; fi
}
timeout() { shift; "$@"; }
''' + choice + '\nprintf "RESULT=%s\\n" "$kcal_boot_on"\n'
                run = subprocess.run(['sh', '-c', driver, 'sh', str(folder), root, kcal], capture_output=True, text=True)
                self.assertEqual(run.returncode, expect, (root, kcal, run.stderr))
                self.assertEqual((folder / 'Image').read_text(), 'none' if is_none else 'ksu')


class PackageTests(unittest.TestCase):
    def test_no_duplicate_ksu_and_fail_on_dtb_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            dirs = []
            for variant in ('ksu', 'none'):
                d = t / variant; d.mkdir(); dirs.append(d)
                (d / 'Image').write_bytes(variant.encode())
                (d / 'BUILD_INFO.txt').write_text(f'SOURCE_COMMIT=abcd\nROOT_VARIANT={variant}\n')
                (d / 'miatoll.config').write_text('CONFIG_DRM_MSM_KCAL_CTRL=y\n' +
                    ('CONFIG_KSU=y\n' if variant == 'ksu' else '# CONFIG_KSU is not set\nCONFIG_KALLSYMS=y\nCONFIG_KALLSYMS_ALL=y\n'))
                for name in ('cust-atoll-ab.dtb', 'curtana-atoll-ab-idp-overlay.dtbo',
                             'excalibur-atoll-ab-idp-overlay.dtbo', 'gram-atoll-ab-idp-overlay.dtbo',
                             'joyeuse-atoll-ab-idp-overlay.dtbo'):
                    (d / name).write_bytes(b'dtb')
            script = (ROOT / 'scripts/package-anykernel.sh').read_text().split('cat > "$STAGE/anykernel.sh" <<\'EOF\'\n', 1)[1].split('\nEOF\n', 1)[0]
            base = t / 'base.zip'
            with zipfile.ZipFile(base, 'w') as z:
                z.writestr('Image', b'ksu')
                z.writestr('anykernel.sh', script)
                z.writestr(package.AK + 'update-binary', 'backend')
            out = t / 'result.zip'
            argv = ['package-volume-experiment.py', '--base', str(base), '--ksu', str(dirs[0]), '--none', str(dirs[1]), '--output', str(out)]
            old = sys.argv
            try:
                sys.argv = argv
                package.main()
                with zipfile.ZipFile(out) as z:
                    result = z.read('anykernel.sh').decode()
                    self.assertLess(result.index('doom_read_key'), result.index('dump_boot;'))
                    self.assertEqual(z.read('Image'), b'ksu')
                    self.assertEqual(z.read('variants/none/Image'), b'none')
                    self.assertNotIn('variants/ksu/Image', z.namelist())
                    self.assertNotIn(package.AK + 'update-binary-installer', z.namelist())
                    syntax = subprocess.run(['sh', '-n'], input=result, text=True, capture_output=True)
                    self.assertEqual(syntax.returncode, 0, syntax.stderr)
                (dirs[1] / 'cust-atoll-ab.dtb').write_bytes(b'different')
                with self.assertRaises(SystemExit):
                    package.main()
            finally:
                sys.argv = old

if __name__ == '__main__':
    unittest.main()
