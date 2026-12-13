#!/usr/bin/env bash
set -euo pipefail
out="$1"; mkdir -p "$out"
server=src/Server/bin/Debug/net10.0/Server.dll
client=src/Client/bin/Debug/net10.0/Client.dll
root=fixtures/Atlas/bin/Debug/net10.0
for mode in match empty refused; do
  file="$root/Atlas.dll"; fragment=ReadAsync; want=0
  if [[ $mode == empty ]]; then fragment=NoSuchMember; fi
  if [[ $mode == refused ]]; then file=$server; want=1; fi
  status=0
  echo "dotnet $client $server $root $file $fragment"
  dotnet "$client" "$server" "$root" "$file" "$fragment" > "$out/$mode.out" 2> "$out/$mode.err" || status=$?
  echo "client exit=$status"
  cat "$out/$mode.out" "$out/$mode.err"
  test "$status" = "$want"
  grep -q 'Server exit code: 0' "$out/$mode.err"
  grep -q 'Protocol: 2026-07-28' "$out/$mode.err"
done
test "$(grep -c '^Atlas.Reader:' "$out/match.out")" = 2
grep -Fx 'Atlas.Reader: System.Threading.Tasks.Task<System.String> ReadAsync(System.String path)' "$out/match.out"
grep -Fx 'Atlas.Reader: System.Threading.Tasks.Task<System.String> ReadAsync(System.String path, System.Threading.CancellationToken cancellationToken)' "$out/match.out"
grep -Fx 'No declarations.' "$out/empty.out"
grep 'refused' "$out/refused.err"
