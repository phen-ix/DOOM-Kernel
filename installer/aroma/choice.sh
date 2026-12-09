# Read AROMA 2.x/3.x selectbox properties; fail closed before partition writes.
# Sourced by anykernel.sh and independently testable on a host shell.
doom_read_choice() {
  file=$1
  [ -f "$file" ] || return 1
  value=$(sed -n 's/^selected\.0=//p' "$file")
  case "$value" in 1|2) printf '%s\n' "$value" ;; *) return 1 ;; esac
}
