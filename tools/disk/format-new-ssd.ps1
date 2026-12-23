# Wipes the new 128 GB SATA SSD (serial YS202010487198HP) completely, hidden partitions included, and makes one NTFS volume E:.
# Stops if the disk is not exactly that one, or if it is a boot or system disk.
$log = 'D:\DualGPU\results\logs\format-new-ssd.log'
try {
    $d = Get-Disk | Where-Object { $_.SerialNumber.Trim() -eq 'YS202010487198HP' }
    if (@($d).Count -ne 1) { throw "disk not found or not unique" }
    if ($d.IsBoot -or $d.IsSystem -or $d.BusType -ne 'SATA' -or $d.Size -gt 130GB) { throw "refusing: boot=$($d.IsBoot) system=$($d.IsSystem) bus=$($d.BusType) size=$($d.Size)" }
    "disk $($d.Number) $($d.FriendlyName) $([math]::Round($d.Size/1GB)) GB: wiping" | Out-File $log -Encoding utf8
    Clear-Disk -Number $d.Number -RemoveData -RemoveOEM -Confirm:$false -ErrorAction Stop
    Initialize-Disk -Number $d.Number -PartitionStyle GPT -ErrorAction SilentlyContinue
    $p = New-Partition -DiskNumber $d.Number -UseMaximumSize -DriveLetter E -ErrorAction Stop
    Format-Volume -DriveLetter E -FileSystem NTFS -NewFileSystemLabel 'SSD' -Confirm:$false -ErrorAction Stop | Out-Null
    Get-Partition -DiskNumber $d.Number | ForEach-Object { "partition $($_.PartitionNumber) $($_.Type) $([math]::Round($_.Size/1MB)) MB letter $($_.DriveLetter)" } | Out-File $log -Append -Encoding utf8
    "DONE free $([math]::Round((Get-Volume -DriveLetter E).SizeRemaining/1GB,1)) GiB" | Out-File $log -Append -Encoding utf8
} catch { "FAILED: $_" | Out-File $log -Append -Encoding utf8 }
