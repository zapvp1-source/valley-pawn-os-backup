# VP - Speed baseline (READ-ONLY). Changes nothing. One compact line of output per PC.
$ErrorActionPreference = 'SilentlyContinue'
$os   = Get-CimInstance Win32_OperatingSystem
$boot = Get-WinEvent -FilterHashtable @{LogName='Microsoft-Windows-Diagnostics-Performance/Operational'; Id=100} -MaxEvents 5
$bootMs = @($boot | ForEach-Object { ([xml]$_.ToXml()).Event.EventData.Data | Where-Object Name -eq 'BootTime' | ForEach-Object { [int]$_.'#text' } })
$startup = @(Get-CimInstance Win32_StartupCommand).Count
$cpu  = [math]::Round((Get-CimInstance Win32_Processor | Measure-Object LoadPercentage -Average).Average)
$c    = Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='C:'"
$top  = Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 5 | ForEach-Object { "$($_.ProcessName):$([math]::Round($_.WorkingSet64/1MB))MB" }
$up   = [math]::Round(((Get-Date) - $os.LastBootUpTime).TotalDays, 1)
"VPBASE pc=$env:COMPUTERNAME lastBootSec=$(if($bootMs.Count){[math]::Round($bootMs[0]/1000)}else{'na'}) avgBootSec=$(if($bootMs.Count){[math]::Round(($bootMs|Measure-Object -Average).Average/1000)}else{'na'}) startupItems=$startup ramTotalGB=$([math]::Round($os.TotalVisibleMemorySize/1MB,1)) ramFreeGB=$([math]::Round($os.FreePhysicalMemory/1MB,1)) cpuPct=$cpu cFreeGB=$([math]::Round($c.FreeSpace/1GB)) uptimeDays=$up procs=$((Get-Process).Count) top=$($top -join ',')"
