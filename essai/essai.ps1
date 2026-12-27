# Fait ce que fait une personne : télécharger, extraire, ouvrir, installer, démarrer. Note tout ce que Windows dit.
$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
$out = Join-Path $HOME 'sorties'
New-Item -ItemType Directory -Force $out | Out-Null
Start-Transcript (Join-Path $out 'journal.txt') | Out-Null
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
function Titre($t) { Write-Host ''; Write-Host "=== $t  ($(Get-Date -Format HH:mm:ss))" }
function Capture($nom) {
  try {
    $b = [System.Windows.Forms.SystemInformation]::VirtualScreen
    $i = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    $g = [System.Drawing.Graphics]::FromImage($i)
    $g.CopyFromScreen($b.Left, $b.Top, 0, 0, $i.Size)
    $i.Save((Join-Path $out "$nom.png"))
    Write-Host "capture $nom : $($b.Width) x $($b.Height)"
  } catch { Write-Host "capture $nom impossible : $_" }
}
function Fenetres { Get-Process | Where-Object { $_.MainWindowTitle } | ForEach-Object { Write-Host "  fenêtre : $($_.ProcessName) | $($_.MainWindowTitle)" } }
function Marque($f) {
  $z = Get-Content -LiteralPath $f -Stream Zone.Identifier -ErrorAction SilentlyContinue
  Write-Host "  marque Internet de $(Split-Path $f -Leaf) : $(if ($z) { $z -join ' ' } else { 'aucune' })"
}

Titre 'Machine'
Get-CimInstance Win32_OperatingSystem | ForEach-Object { Write-Host "$($_.Caption) $($_.Version) $($_.OSArchitecture)" }
Get-CimInstance Win32_VideoController | ForEach-Object { Write-Host "carte : $($_.Name) $($_.DriverVersion)" }
Write-Host "mémoire : $([math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)) Go"

Titre 'Protections'
$e = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer' -ErrorAction SilentlyContinue
Write-Host "SmartScreen (réglage de l'explorateur) : [$($e.SmartScreenEnabled)]"
$p = Get-ItemProperty 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\System' -ErrorAction SilentlyContinue
Write-Host "SmartScreen (règle de l'administrateur) : [$($p.EnableSmartScreen)] [$($p.ShellSmartScreenLevel)]"
$c = Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\CI\Policy' -ErrorAction SilentlyContinue
Write-Host "Contrôle intelligent des applications : [$($c.VerifiedAndReputablePolicyState)]"
try { Get-MpComputerStatus | Format-List AMRunningMode, AntivirusEnabled, RealTimeProtectionEnabled, IoavProtectionEnabled, AntivirusSignatureVersion, AntivirusSignatureLastUpdated } catch { Write-Host "Defender ne répond pas : $_" }

$url = 'https://github.com/kaishouziaux-art/perfect-crop-versions/raw/main/PerfectCrop-1.4.0-installateur-leger.zip'
$dl = Join-Path $HOME 'Downloads'
New-Item -ItemType Directory -Force $dl | Out-Null
function Navigateur($exe, $nom, $args_) {
  $x = @("$env:ProgramFiles\$exe", "${env:ProgramFiles(x86)}\$exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
  if (-not $x) { Write-Host "$nom absent"; return }
  Titre "Téléchargement avec $nom"
  Get-ChildItem $dl -Filter 'PerfectCrop*' | Remove-Item -Force
  $prof = Join-Path $env:TEMP "profil-$nom"
  Start-Process $x -ArgumentList (@('--no-first-run', '--no-default-browser-check', '--start-maximized', "--user-data-dir=$prof") + $args_ + $url)
  for ($i = 0; $i -lt 50; $i++) { Start-Sleep 2; if (Get-ChildItem $dl -Filter 'PerfectCrop*.zip') { break } }
  Start-Sleep 4
  Capture "10-$nom"
  Get-ChildItem $dl | ForEach-Object { Write-Host "  $($_.Name) $($_.Length)" }
  Get-ChildItem $dl -Filter 'PerfectCrop*.zip' | ForEach-Object { Marque $_.FullName }
  Fenetres
  Get-Process msedge, chrome -ErrorAction SilentlyContinue | Stop-Process -Force
  Start-Sleep 2
}
Navigateur 'Google\Chrome\Application\chrome.exe' 'chrome' @()
Navigateur 'Microsoft\Edge\Application\msedge.exe' 'edge' @()
$zip = Get-ChildItem $dl -Filter 'PerfectCrop*.zip' | Select-Object -First 1 -ExpandProperty FullName
if (-not $zip) {
  Write-Host 'aucun navigateur n''a rendu le fichier : téléchargement direct, avec la marque Internet que pose un navigateur'
  $zip = Join-Path $dl 'PerfectCrop-1.4.0-installateur-leger.zip'
  Invoke-WebRequest $url -OutFile $zip -UseBasicParsing
  Set-Content -LiteralPath $zip -Stream Zone.Identifier -Value "[ZoneTransfer]`r`nZoneId=3`r`nHostUrl=$url"
}
Write-Host "sha256 $((Get-FileHash $zip).Hash)"

Titre 'Antivirus de Windows'
$mp = Join-Path $env:ProgramFiles 'Windows Defender\MpCmdRun.exe'
if (Test-Path $mp) {
  & $mp -SignatureUpdate 2>&1 | Select-Object -Last 3
  & $mp -Scan -ScanType 3 -File $zip 2>&1 | Select-Object -Last 6
  Write-Host "code du contrôle du zip : $LASTEXITCODE (0 = rien trouvé, 2 = menace)"
} else { Write-Host 'MpCmdRun absent' }

Titre 'Extraction par Windows'
$dst = Join-Path $dl 'extrait'
New-Item -ItemType Directory -Force $dst | Out-Null
$sh = New-Object -ComObject Shell.Application
$sh.NameSpace($dst).CopyHere($sh.NameSpace($zip).Items(), 16)
for ($i = 0; $i -lt 60; $i++) { Start-Sleep 1; $exe = Get-ChildItem $dst -Recurse -Filter '*.exe' | Select-Object -First 1; if ($exe -and $exe.Length -gt 70MB) { break } }
$exe = $exe.FullName
Get-ChildItem $dst -Recurse | ForEach-Object { Write-Host "  $($_.Name) $($_.Length)" }
Marque $exe
Get-AuthenticodeSignature $exe | Format-List Status, StatusMessage, SignerCertificate
if (Test-Path $mp) { & $mp -Scan -ScanType 3 -File $exe 2>&1 | Select-Object -Last 3; Write-Host "code du contrôle de l'installateur : $LASTEXITCODE" }

Titre 'Premier lancement, comme un double-clic'
# Sur un Windows de particulier, cette protection est active d'origine : on l'allume ici si la machine d'essai l'a éteinte.
if (-not $e.SmartScreenEnabled -or $e.SmartScreenEnabled -eq 'Off') {
  Set-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer' -Name SmartScreenEnabled -Value 'Warn'
  Write-Host 'protection SmartScreen allumée sur la machine d''essai'
}
Get-Process explorer -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  explorateur en marche, session $($_.SessionId)" }
Write-Host "  session de l'essai : $((Get-Process -Id $PID).SessionId)"
Start-Process explorer.exe -ArgumentList "`"$exe`""
Start-Sleep 14
Capture '20-double-clic'
Fenetres
Get-Process smartscreen, consent, 'PerfectCrop*', 'Au_*' -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  processus : $($_.ProcessName) $($_.Id)" }
[System.Windows.Forms.SendKeys]::SendWait('{TAB}'); Start-Sleep 1
[System.Windows.Forms.SendKeys]::SendWait('{ENTER}'); Start-Sleep 3
Capture '21-informations'
[System.Windows.Forms.SendKeys]::SendWait('{ESC}'); Start-Sleep 2
Get-Process 'PerfectCrop*', smartscreen -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Get-WinEvent -LogName 'Microsoft-Windows-SmartScreen/Debug' -MaxEvents 10 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  $($_.Message)" }

Titre 'Installation'
$net = Join-Path $env:TEMP 'installateur.exe'
Copy-Item $exe $net; Unblock-File $net
$t = Get-Date
$i = Start-Process $net -ArgumentList '/S' -PassThru
$i.WaitForExit(180000) | Out-Null
Write-Host "code $($i.ExitCode) en $([int]((Get-Date) - $t).TotalSeconds) s"
$app = Join-Path $env:LOCALAPPDATA 'Programs\Perfect Crop'
Get-ChildItem $app -Recurse | Where-Object { -not $_.PSIsContainer } | ForEach-Object { Write-Host "  $($_.FullName.Substring($app.Length + 1)) $($_.Length)" }
$pc = Join-Path $app 'perfect-crop.exe'
Marque $pc
if (Test-Path $mp) { & $mp -Scan -ScanType 3 -File $app 2>&1 | Select-Object -Last 3; Write-Host "code du contrôle du dossier installé : $LASTEXITCODE" }

Titre 'Démarrage'
$photo = Join-Path $HOME 'Pictures\Plage d''été.jpg'
New-Item -ItemType Directory -Force (Split-Path $photo) | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'plage.jpg') $photo
$t = Get-Date
$a = Start-Process $pc -ArgumentList "`"$photo`"" -PassThru
foreach ($n in 5, 10, 20, 40) {
  while (((Get-Date) - $t).TotalSeconds -lt $n) { Start-Sleep -Milliseconds 300 }
  Capture ('30-apres-{0:00}s' -f $n)
}
$a.Refresh()
Write-Host "en marche : $(-not $a.HasExited), mémoire $([int]($a.WorkingSet64 / 1MB)) Mo, processeur $([int]$a.TotalProcessorTime.TotalSeconds) s"
Fenetres
[System.Windows.Forms.SendKeys]::SendWait('{F3}'); Start-Sleep 15; Capture '31-plugins'
[System.Windows.Forms.SendKeys]::SendWait('{ESC}'); Start-Sleep 2
[System.Windows.Forms.SendKeys]::SendWait('^k'); Start-Sleep 3; Capture '32-recherche'
[System.Windows.Forms.SendKeys]::SendWait('{ESC}'); Start-Sleep 1
[System.Windows.Forms.SendKeys]::SendWait('^+e'); Start-Sleep 4; Capture '33-exporter'
[System.Windows.Forms.SendKeys]::SendWait('{ESC}'); Start-Sleep 1
$a.Refresh(); Write-Host "toujours en marche : $(-not $a.HasExited)"
if (-not $a.HasExited) { $a.CloseMainWindow() | Out-Null; Start-Sleep 4; Capture '34-fermeture'; $a.Refresh(); Write-Host "fermée : $($a.HasExited)" }
Get-Process perfect-crop -ErrorAction SilentlyContinue | Stop-Process -Force
$data = Join-Path $env:LOCALAPPDATA 'Perfect Crop'
Get-ChildItem $data -Recurse -ErrorAction SilentlyContinue | Select-Object -First 40 | ForEach-Object { Write-Host "  $($_.FullName.Substring($data.Length + 1)) $($_.Length)" }
Get-ChildItem $data -Recurse -Include *.txt, *.log, preferences.json -ErrorAction SilentlyContinue | ForEach-Object { Copy-Item $_.FullName (Join-Path $out "donnees-$($_.Name)") }
Get-WinEvent -FilterHashtable @{ LogName = 'Application'; Level = 2; StartTime = $t } -ErrorAction SilentlyContinue | Where-Object { $_.Message -match 'perfect' } | Select-Object -First 5 | ForEach-Object { Write-Host "  erreur notée par Windows : $($_.Message)" }

Titre 'Mesure de vitesse'
$m = Start-Process $pc -ArgumentList '--mesure' -PassThru -RedirectStandardOutput (Join-Path $out 'mesure.txt') -RedirectStandardError (Join-Path $out 'mesure-erreurs.txt')
if (-not $m.WaitForExit(150000)) { Write-Host 'mesure arrêtée après 150 s'; $m.Kill() } else { Write-Host "mesure finie, code $($m.ExitCode)" }

Titre 'Désinstallation'
Start-Process (Join-Path $app 'desinstaller.exe') -ArgumentList '/S' -Wait
Start-Sleep 8
Write-Host "dossier du logiciel encore là : $(Test-Path $app)"
Get-ChildItem $app -Recurse -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  reste : $($_.FullName)" }
Write-Host "clé de désinstallation encore là : $(Test-Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\PerfectCrop')"
Titre 'Fin'
Stop-Transcript | Out-Null
exit 0
