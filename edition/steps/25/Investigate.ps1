param([string]$Version)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
if ($args.Count -ne 0 -or $Version -cnotin '1.0.0','1.1.0','1.2.0','1.3.0','invalid') {
    [Console]::Error.WriteLine('failed - check the version')
    exit 2
}
$folder = "Evidence $Version"
try {
    $null = New-Item -ItemType Directory -Path $folder
    Set-Content -LiteralPath "$folder/input.txt" -Value "decide $Version" -Encoding utf8
    $out = "$folder/stdout.json"
    $err = "$folder/stderr.txt"
    dotnet Client/bin/Debug/net10.0/Client.dll decide $Version 1> $out 2> $err
    $rc = $LASTEXITCODE
    $result = $rc
    $decision = switch ($rc) {
        0 { 'found' }
        1 { 'absent' }
        4 { 'inconclusive' }
        2 { 'failed' }
        default { 'failed' }
    }

    $expected = '{"version":"' + $Version + '","decision":"' + $decision + '"}'
    Set-Content -LiteralPath "$folder/expected.json" -Value $expected -Encoding utf8
    $lines = @(Get-Content -LiteralPath $out -Encoding utf8)
    if ($rc -notin 0,1,4,2 -or $lines.Count -ne 1 -or $lines[0] -cne $expected) {
        $decision = 'failed'
        $result = 2
    }
    $summary = "version=$Version decision=$decision client=$rc script=$result"
    Set-Content -LiteralPath "$folder/summary.txt" -Value $summary -Encoding utf8
    $summary
    exit $result
}
catch {
    [Console]::Error.WriteLine('failed - check the launcher and choose a fresh writable folder')
    exit 2
}
