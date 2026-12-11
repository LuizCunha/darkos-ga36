$ErrorActionPreference='Stop'
$out=Join-Path $PSScriptRoot '..\outputs\gameplay-boot-evidence-20261211'
[IO.Directory]::CreateDirectory($out) | Out-Null
$status=Join-Path $out 'read-status.json'
try {
    $disk=Get-Disk -Number 1
    $part=Get-Partition -DiskNumber 1 -PartitionNumber 1
    if($disk.SerialNumber.Trim() -ne '20240418000000' -or $disk.Size -ne 62534975488 -or $disk.IsBoot -or $disk.IsSystem -or $part.Offset -ne 134217728 -or $part.Size -ne 2147483648){throw 'Unexpected device identity or partition layout'}
    $target=Join-Path $out 'root-after-gameplay.ext4'
    $source=[IO.File]::Open('\\.\PhysicalDrive1',[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::ReadWrite)
    try {
        $dest=[IO.File]::Open($target,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
        try {
            [void]$source.Seek($part.Offset,[IO.SeekOrigin]::Begin)
            $buf=New-Object byte[] 4194304
            $remaining=[int64]$part.Size
            while($remaining -gt 0){
                $n=$source.Read($buf,0,[int][Math]::Min($remaining,$buf.Length))
                if($n -eq 0){throw 'Unexpected end of device'}
                $dest.Write($buf,0,$n);$remaining-=$n
                if($remaining % 67108864 -eq 0){@{state='reading';copied=$part.Size-$remaining}|ConvertTo-Json|Set-Content $status}
            }
            $dest.Flush($true)
        } finally {$dest.Dispose()}
    } finally {$source.Dispose()}
    @{state='complete';bytes=(Get-Item $target).Length;sha256=(Get-FileHash $target -Algorithm SHA256).Hash;path=$target}|ConvertTo-Json|Set-Content $status
} catch {
    @{state='failed';error=$_.Exception.Message}|ConvertTo-Json|Set-Content $status
    exit 1
}
