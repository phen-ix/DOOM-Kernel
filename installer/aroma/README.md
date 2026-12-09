# Experimental AROMA installer — NOT DEVICE-TESTED

The experimental workflow `DOOM Kernel — AROMA experiment (manual)` builds separate
KSU and no-built-in-root kernels and produces a workflow artifact, not a release
and not `ci-latest`. It runs on pushes to the dedicated experimental branch. No image has been
boot-tested, and the AROMA executable and its 32-bit compatibility with this
OrangeFox build and touch panel have not been verified. The interface is a
basic prototype, not a finished modern theme. Keep known-good boot and dtbo
backups and recovery access; do not treat a successful build as proof it boots.

AROMA 3.00 executable is a third-party prebuilt ARM32 binary from AGNi
`psndna88/AGNi_pureMIUI` pinned at commit
`e39d12dfcf6378c7b8b5adbe4dfad19e58d90158` and SHA-256
`4cae76198f50374149168faa5ca7ce51840cfb86865a3d3b2ac74b337cd558d1`.
It has not been independently audited or matched to source. Pinning identifies
bytes; it is not proof of safety or compatibility. AROMA UI resources are from
upstream amarullz/AROMA-Installer commit de82ccc5c4f832ef2a495300f2c4a85c74a9a4d3.
Validate licensing and replace or build a verified binary before distribution.

The installer uses AROMA to run the pinned AnyKernel3 backend. Selection files
`doom-root.prop` and `doom-kcal.prop` must each contain exactly one valid
`selected.0`; any missing or invalid selection aborts before `dump_boot` or
partition writes. Root choice 1 means KSU, 2 no built-in KSU. KCal 1 means off,
2 on. Device assertions remain in the AnyKernel backend. DTB/DTBO artifacts
must match between builds or packaging fails. The upstream AROMA cancellation,
UI touch handling and output status propagation have not been device-tested.

The no-KSU variant is not a guarantee of a root-free boot: AnyKernel preserves
the existing ramdisk. Restore an appropriate clean ROM boot image if needed.
No APatch/Aster is installed; their compatibility needs separate testing.
`KALLSYMS_ALL` increases symbol availability; access restrictions still need
security checks. No SuperKey is embedded or requested.

The workflow artifact downloads as an outer GitHub ZIP containing the inner
flashable ZIP and its SHA-256. Do not flash the outer artifact. The normal CI
workflow and `ci-latest` release are not modified by this experimental workflow.
