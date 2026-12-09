#!/usr/bin/env python3
"""Construct an experimental volume-key AnyKernel3 ZIP; never touches devices."""
import argparse
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent.parent
AK = 'META-INF/com/google/android/'


def require(ok, msg):
    if not ok:
        raise SystemExit('ERROR: ' + msg)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--base', required=True, type=Path)
    p.add_argument('--ksu', required=True, type=Path, help='KSU artifacts directory')
    p.add_argument('--none', required=True, type=Path, help='rootless artifacts directory')
    p.add_argument('--output', required=True, type=Path)
    args = p.parse_args()
    for folder, variant in ((args.ksu, 'ksu'), (args.none, 'none')):
        cfg = (folder / 'miatoll.config').read_text()
        info = (folder / 'BUILD_INFO.txt').read_text()
        require('ROOT_VARIANT=' + variant in info.splitlines(), 'wrong build metadata: ' + variant)
        require('CONFIG_DRM_MSM_KCAL_CTRL=y' in cfg.splitlines(), 'KCal missing: ' + variant)
        if variant == 'ksu':
            require('CONFIG_KSU=y' in cfg.splitlines(), 'KSU missing')
        else:
            require('# CONFIG_KSU is not set' in cfg.splitlines(), 'KSU not disabled')
            for setting in ('CONFIG_KALLSYMS=y', 'CONFIG_KALLSYMS_ALL=y'):
                require(setting in cfg.splitlines(), setting + ' missing')
    def source(folder):
        entries = (folder / 'BUILD_INFO.txt').read_text().splitlines()
        return next((x for x in entries if x.startswith('SOURCE_COMMIT=')), None)
    require(source(args.ksu) and source(args.ksu) == source(args.none), 'source commits differ')
    for name in ('cust-atoll-ab.dtb', 'curtana-atoll-ab-idp-overlay.dtbo',
                 'excalibur-atoll-ab-idp-overlay.dtbo', 'gram-atoll-ab-idp-overlay.dtbo',
                 'joyeuse-atoll-ab-idp-overlay.dtbo'):
        require((args.ksu / name).read_bytes() == (args.none / name).read_bytes(), name + ' differs between variants')
    with zipfile.ZipFile(args.base) as z:
        require(z.testzip() is None, 'base ZIP corrupt')
        entries = {n: z.read(n) for n in z.namelist() if not n.endswith('/')}
    require(entries['Image'] == (args.ksu / 'Image').read_bytes(), 'base Image differs from KSU build')
    original = entries['anykernel.sh'].decode()
    start = original.index('ui_print " ";\nui_print "  KCal:')
    end = original.index('\ndump_boot;', start)
    choice = (ROOT / 'installer/volume/choice.sh').read_text()
    entries['anykernel.sh'] = (original[:start] + choice + original[end:]).encode()
    # The base ZIP already contains the KSU Image. Never duplicate it.
    entries['variants/none/Image'] = (args.none / 'Image').read_bytes()
    entries['variants/ksu/miatoll.config'] = (args.ksu / 'miatoll.config').read_bytes()
    entries['variants/none/miatoll.config'] = (args.none / 'miatoll.config').read_bytes()
    entries['EXPERIMENTAL.txt'] = (ROOT / 'installer/volume/README.md').read_bytes()
    entries['README.txt'] = entries['EXPERIMENTAL.txt']
    entries['PACKAGE_INFO.txt'] = b'PROJECT=DOOM Kernel\nPACKAGE=VOLUME-EXPERIMENTAL\nVARIANTS=KSU,NO_BUILTIN_ROOT\nRUNTIME_TESTED=no\n'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o100755 if name in (AK + 'update-binary',) else 0o100644) << 16
            z.writestr(info, data)
    with zipfile.ZipFile(args.output) as z:
        require(z.testzip() is None, 'output ZIP corrupt')
    print('EXPERIMENTAL ZIP (not device-tested):', args.output)


if __name__ == '__main__':
    main()
