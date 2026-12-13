mkdir -p /tmp/routes
s=src/Server/bin/Debug/net10.0/Server.dll
r="$PWD/fixtures/Atlas/bin/Debug/net10.0"
p="$r/Atlas.dll"
run() { name=$1; shift; echo "+ $*" ; timeout 24s "$@" >/tmp/routes/$name.out 2>/tmp/routes/$name.err; echo "exit=$?"; cat /tmp/routes/$name.out; cat /tmp/routes/$name.err; echo; }
run abs postman mcp tools list --protocol-version 2026-07-28 --json --allow-stdio --command "dotnet $PWD/$s --root $r"
run rel postman mcp tools list --protocol-version 2026-07-28 --json --allow-stdio --command "dotnet $s --root $r"
run call postman mcp tools call search_api --protocol-version 2026-07-28 --arg "path=$p" --arg nameContains=ReadAsync --json --allow-stdio --command "dotnet $s --root $r"
for frag in NoSuchMember ReadAsync; do
  file="$p"; if [ "$frag" = ReadAsync ]; then file="$PWD/$s"; fi
  run "$frag" postman mcp tools call search_api --protocol-version 2026-07-28 --arg "path=$file" --arg nameContains="$frag" --json --allow-stdio --command "dotnet $s --root $r"
done
