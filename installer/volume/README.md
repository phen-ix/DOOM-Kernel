# Experimental volume-key installer — not device-tested

No AROMA binary or graphical interface is included. AnyKernel3 first verifies
the device, then asks for each explicit choice using the volume keys. Root:
UP = KSU, DOWN = no built-in KSU. KCal: UP = on, DOWN = off. Each prompt has a
30 second timeout; missing tools, missing input, or an invalid event abort
before `dump_boot` and before writing partitions. Do not hold a key across
both prompts. Actual getevent and timeout availability and key events must be
verified on the target OrangeFox build before relying on this installer.

The root of the ZIP contains the KSU Image exactly once; only the no-KSU image
is stored separately. This does not change the need to build the kernel twice.
The installer writes boot and dtbo and preserves the existing boot ramdisk, so
no built-in KSU does not guarantee removal of pre-existing ramdisk root. APatch
and Aster are not installed and compatibility has not been tested. Back up
boot and dtbo and verify recovery access before any device test.

The experimental workflow uploads an Actions artifact only, not a release.
Download its outer artifact ZIP, then extract the inner flashable ZIP. Never
flash the outer artifact. Successful build and host tests do not establish
OrangeFox compatibility or prove that the kernel boots.
