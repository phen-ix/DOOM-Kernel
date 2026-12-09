import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('package_aroma', ROOT / 'scripts/package-aroma.py')
package = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(package)


class ChoiceTests(unittest.TestCase):
    def test_values_and_missing_and_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            prop = Path(tmp) / 'choice.prop'
            for content, success in [('selected.0=1\n', True), ('selected.0=2\n', True),
                                     ('selected.0=0\n', False), ('selected.0=1\nselected.0=2\n', False),
                                     ('other=1\n', False)]:
                prop.write_text(content)
                result = subprocess.run(['sh', '-c', '. "$1"; doom_read_choice "$2"', 'sh',
                                         str(ROOT / 'installer/aroma/choice.sh'), str(prop)], capture_output=True)
                self.assertEqual(result.returncode == 0, success, content)
            prop.unlink()
            result = subprocess.run(['sh', '-c', '. "$1"; doom_read_choice "$2"', 'sh',
                                     str(ROOT / 'installer/aroma/choice.sh'), str(prop)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)


class PackageTests(unittest.TestCase):
    def test_package_checks_selection_before_boot_and_requires_matching_dtbs(self):
        import hashlib
        import sys
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            binary = t / 'binary'; binary.write_bytes(b'\x7fELF-test')
            package.AROMA_SHA256 = hashlib.sha256(binary.read_bytes()).hexdigest()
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
            resources = t / 'resources'
            for name in ('fonts', 'icons', 'ttf'):
                (resources / name).mkdir(parents=True)
                (resources / name / 'fixture').write_text('fixture')
            out = t / 'result.zip'
            argv = ['package-aroma.py', '--base', str(base), '--ksu', str(dirs[0]), '--none', str(dirs[1]),
                    '--aroma-binary', str(binary), '--aroma-resources', str(resources), '--output', str(out)]
            old = sys.argv
            try:
                sys.argv = argv
                package.main()
                with zipfile.ZipFile(out) as z:
                    result = z.read('anykernel.sh').decode()
                    self.assertLess(result.index('doom_read_choice'), result.index('dump_boot;'))
                    self.assertIn('$AKHOME/variants/none/Image', result)
                    self.assertEqual(z.read(package.AK + 'update-binary-installer'), b'backend')
                    syntax = subprocess.run(['sh', '-n'], input=result, text=True, capture_output=True)
                    self.assertEqual(syntax.returncode, 0, syntax.stderr)
                (dirs[1] / 'cust-atoll-ab.dtb').write_bytes(b'different')
                with self.assertRaises(SystemExit):
                    package.main()
            finally:
                sys.argv = old

if __name__ == '__main__':
    unittest.main()
