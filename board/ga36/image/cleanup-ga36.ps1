param(
 [Parameter(Mandatory)][string]$Keep,
 [Parameter(Mandatory)][string]$KeepHash,
 [Parameter(Mandatory)][string]$Old,
 [Parameter(Mandatory)][string]$OldHash,
 [switch]$Apply
)
$ErrorActionPreference='Stop'
$desktop=[Environment]::GetFolderPath('Desktop')
$root=Join-Path $desktop 'projeto_firmware\ga36-lab\images'
function Get-VerifiedBuild([string]$relative,[string]$expected){
 if($relative -notmatch '^[a-z0-9_-]+\\darkos-ga36-(?:v[0-9]+\.[0-9]+(?:\.[0-9]+)?-)?[a-z0-9_-]+\.img$' -or $expected -notmatch '^[a-f0-9]{64}$'){throw 'Invalid path or hash'}
 $path=$desktop
 foreach($part in ('projeto_firmware\ga36-lab\images\'+$relative).Split('\')){
  $path=Join-Path $path $part
  $item=Get-Item -LiteralPath $path
  if($item.Attributes -band [IO.FileAttributes]::ReparsePoint){throw "Link rejected $path"}
 }
 if($item.PSIsContainer -or !$item.FullName.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Unexpected target'}
 if((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $expected){throw "Hash mismatch $path"}
 return $item.FullName
}
if($Keep -eq $Old -or $KeepHash -eq $OldHash){throw 'Expected distinct builds'}
$before=(Get-PSDrive C).Free
$current=Get-VerifiedBuild $Keep $KeepHash
$previous=Get-VerifiedBuild $Old $OldHash
if($Apply){
 Remove-Item -LiteralPath $previous -ErrorAction Stop
 if((Test-Path -LiteralPath $previous) -or !(Test-Path -LiteralPath $current)){throw 'Check cleanup'}
}
[ordered]@{applied=$Apply.IsPresent;kept=$Keep;kept_sha256=$KeepHash;obsolete=$Old;obsolete_sha256=$OldHash;free_before=$before;free_after=(Get-PSDrive C).Free} | ConvertTo-Json
