#!/usr/bin/env bash
setup_failed() {
    printf '%s\n' 'failed - check the version and choose a fresh writable folder' >&2
    exit 2
}
[[ $# == 1 ]] || setup_failed
case "$1" in
    1.0.0|1.1.0|1.2.0|1.3.0|invalid) v=$1 ;;
    *) setup_failed ;;
esac
folder="Evidence $v"
mkdir "$folder" || setup_failed
printf 'decide %s\n' "$v" >"$folder/input.txt" || setup_failed

if dotnet Client/bin/Debug/net10.0/Client.dll decide "$v" >"$folder/stdout.json" 2>"$folder/stderr.txt"; then
    rc=0
else
    rc=$?
fi
result=$rc
case "$rc" in
    0) decision=found ;;
    1) decision=absent ;;
    4) decision=inconclusive ;;
    2) decision=failed ;;
    *) decision=failed; result=2 ;;
esac

printf -v expected '{"version":"%s","decision":"%s"}' "$v" "$decision"
printf '%s\n' "$expected" >"$folder/expected.json" || setup_failed
mapfile -t lines <"$folder/stdout.json" || setup_failed
if (( ${#lines[@]} != 1 )) || [[ ${lines[0]%$'\r'} != "$expected" ]]; then
    decision=failed
    result=2
fi
printf 'version=%s decision=%s client=%s script=%s\n' "$v" "$decision" "$rc" "$result" >"$folder/summary.txt" || setup_failed
cat "$folder/summary.txt" || setup_failed
exit "$result"
