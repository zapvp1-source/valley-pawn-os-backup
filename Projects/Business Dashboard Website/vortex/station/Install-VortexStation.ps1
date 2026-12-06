# Vortex Station - store PC setup (runs as SYSTEM from Intune, Platform script, 64-bit).
# 1) vortex-launch: link so the Bravo tile in Vortex opens Bravo  2) Edge rules: Vortex may open it with no prompt,
# sites limited to the work list  3) Edge opens Vortex at sign-in. Safe to run again.
$ErrorActionPreference = "Stop"
$root = "C:\ProgramData\Vortex"; New-Item -ItemType Directory -Force -Path $root | Out-Null

# --- launcher: only names on this list can be opened ---
@'
param([string]$uri)
$name = ($uri -replace '^vortex-launch:/*','' -replace '[^a-z0-9]','').ToLower()
$log = "C:\ProgramData\Vortex\launch.log"
function Find-Bravo {
  $dirs = @("$env:APPDATA\Microsoft\Windows\Start Menu\Programs","$env:ProgramData\Microsoft\Windows\Start Menu\Programs","$env:PUBLIC\Desktop","$env:USERPROFILE\Desktop")
  foreach ($d in $dirs) { if (Test-Path $d) { $f = Get-ChildItem $d -Recurse -Include *Bravo*.appref-ms,*Bravo*.lnk -ErrorAction SilentlyContinue | Select-Object -First 1; if ($f) { return $f.FullName } } }
  $exe = Get-ChildItem "$env:LOCALAPPDATA\Apps\2.0" -Recurse -Filter "Bravo*.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($exe) { return $exe.FullName }
  return $null
}
$allowed = @{ "bravo" = { Find-Bravo } }
if (-not $allowed.ContainsKey($name)) { Add-Content $log "$(Get-Date -f s) refused $name"; exit 1 }
$target = & $allowed[$name]
if (-not $target) { Add-Content $log "$(Get-Date -f s) $name not found"; exit 2 }
$p = Get-Process | Where-Object { $_.ProcessName -like "Bravo*" -and $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if ($p) { (New-Object -ComObject WScript.Shell).AppActivate($p.Id) | Out-Null } else { Start-Process $target }
Add-Content $log "$(Get-Date -f s) opened $name"
'@ | Set-Content -Encoding UTF8 "$root\launch.ps1"

$k = "HKLM:\SOFTWARE\Classes\vortex-launch"
New-Item -Force -Path "$k\shell\open\command" | Out-Null
Set-ItemProperty $k "(default)" "URL:Vortex Launch"; Set-ItemProperty $k "URL Protocol" ""
Set-ItemProperty "$k\shell\open\command" "(default)" "powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$root\launch.ps1`" `"%1`""

# --- Edge rules ---
$e = "HKLM:\SOFTWARE\Policies\Microsoft\Edge"; New-Item -Force -Path $e | Out-Null
Set-ItemProperty $e "AutoLaunchProtocolsFromOrigins" '[{"protocol":"vortex-launch","allowed_origins":["https://vortex-wq2.pages.dev"]}]'
Set-ItemProperty $e "HomepageLocation" "https://vortex-wq2.pages.dev/?station=1"
Set-ItemProperty $e "RestoreOnStartup" 4 -Type DWord
New-Item -Force -Path "$e\RestoreOnStartupURLs" | Out-Null; Set-ItemProperty "$e\RestoreOnStartupURLs" "1" "https://vortex-wq2.pages.dev/?station=1"
Set-ItemProperty $e "InPrivateModeAvailability" 1 -Type DWord
Set-ItemProperty $e "DeveloperToolsAvailability" 2 -Type DWord
# Work sites only. Everything else is blocked.
$allow = @("vortex-wq2.pages.dev","ebay.com","ebayimg.com","ebaystatic.com","chekkit.io","zoom.us","gusto.com","gunbroker.com","amazon.com","slack.com","slack-edge.com","microsoftonline.com","live.com","google.com","gstatic.com","googleapis.com","accounts.google.com","bravostoresystems.com","vsp.virginia.gov","atf.gov","fbi.gov")
Remove-Item -Force -Recurse "$e\URLAllowlist","$e\URLBlocklist" -ErrorAction SilentlyContinue
New-Item -Force -Path "$e\URLAllowlist" | Out-Null; $i=1; foreach ($d in $allow) { Set-ItemProperty "$e\URLAllowlist" "$i" $d; $i++ }
New-Item -Force -Path "$e\URLBlocklist" | Out-Null; Set-ItemProperty "$e\URLBlocklist" "1" "*"
"ok" | Set-Content "$root\installed.txt"
