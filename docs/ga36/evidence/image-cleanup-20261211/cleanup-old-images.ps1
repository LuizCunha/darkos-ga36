$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath 'C:\Users\Luiz Henrique\Desktop\projeto_firmware\ga36-lab\images').Path.TrimEnd('\')
$keep=(Resolve-Path -LiteralPath (Join-Path $root 'runtime-panel2-20261211\darkos-ga36-panel2-brilho-audio-pt-20261211.img')).Path
$expected='725446b17e7a13be459d785c6e983bc51a7edaf675b61aae91d96beb08b31389'
if ((Get-FileHash -LiteralPath $keep -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) { throw 'Latest image hash mismatch; cleanup cancelled' }
$targets=@(Get-ChildItem -LiteralPath $root -Recurse -File | Where-Object { $_.Name -match '^darkos-ga36-.*\.img(\.gz)?$' -and $_.FullName -ne $keep })
foreach ($item in $targets) {
    $resolved=(Resolve-Path -LiteralPath $item.FullName).Path
    if (-not $resolved.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase)) { throw "Outside images directory: $resolved" }
    $current=Get-Item -LiteralPath $resolved
    while ($current.FullName -ne $root) {
        if ($current.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse point rejected: $($current.FullName)" }
        $current=Get-Item -LiteralPath ([IO.Path]::GetDirectoryName($current.FullName))
    }
}
$before=(Get-PSDrive C).Free
$auditDir=Join-Path $PSScriptRoot '..\outputs\image-cleanup-20261211'
New-Item -ItemType Directory -Path $auditDir -Force | Out-Null
$plan=@($targets | Select-Object FullName,Length)
$plan | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $auditDir 'planned-files.json') -Encoding utf8
$deleted=@()
foreach ($item in $targets) {
    Remove-Item -LiteralPath $item.FullName -Force
    if (Test-Path -LiteralPath $item.FullName) { throw "Removal failed: $($item.FullName)" }
    $deleted += [pscustomobject]@{path=$item.FullName;bytes=$item.Length}
    $deleted | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $auditDir 'deleted-files.json') -Encoding utf8
}
if (-not (Test-Path -LiteralPath $keep)) { throw 'Latest image unexpectedly missing' }
$report=[ordered]@{date='2026-12-11';scope=$root;deleted_count=$deleted.Count;deleted_bytes=($deleted | Measure-Object bytes -Sum).Sum;free_before=$before;free_after=(Get-PSDrive C).Free;preserved_image=$keep;preserved_image_sha256=$expected;metadata_preserved=$true;original_backup_accessed=$false;extracted_games_accessed=$false;physical_card_accessed=$false}
$report | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $auditDir 'report.json') -Encoding utf8
$report | ConvertTo-Json -Depth 4
