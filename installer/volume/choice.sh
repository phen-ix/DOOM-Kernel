# Fail closed: no partition is written unless both choices are explicit.
command -v getevent >/dev/null 2>&1 || abort "getevent missing; nothing flashed";
command -v timeout >/dev/null 2>&1 || abort "timeout missing; nothing flashed";
doom_read_key() {
  timeout 30 getevent -lq 2>/dev/null | grep -m 1 -E 'KEY_VOLUME(UP|DOWN)[[:space:]]+DOWN';
}
ui_print " ";
ui_print "ROOT: VOL UP = KernelSU | VOL DOWN = no built-in root";
ui_print "Press a volume key within 30 seconds; timeout cancels.";
root_key=$(doom_read_key);
case "$root_key" in
  *KEY_VOLUMEUP*) ui_print "Selected: KernelSU" ;;
  *KEY_VOLUMEDOWN*)
    cp "$AKHOME/variants/none/Image" "$AKHOME/Image" || abort "No-root Image unavailable; nothing flashed";
    ui_print "Selected: no built-in root" ;;
  *) abort "Root selection timed out or failed; nothing flashed" ;;
esac;
ui_print " ";
ui_print "KCAL: VOL UP = ON | VOL DOWN = OFF";
ui_print "Press a volume key within 30 seconds; timeout cancels.";
kcal_key=$(doom_read_key);
case "$kcal_key" in
  *KEY_VOLUMEUP*) kcal_boot_on=1; ui_print "KCal: ON" ;;
  *KEY_VOLUMEDOWN*) kcal_boot_on=0; ui_print "KCal: OFF" ;;
  *) abort "KCal selection timed out or failed; nothing flashed" ;;
esac;
