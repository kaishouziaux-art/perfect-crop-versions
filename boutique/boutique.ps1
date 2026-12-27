# Le paquet de la boutique Microsoft : fait sans Windows par boutique.py, est-il accepté par Windows ? Se pose-t-il, démarre-t-il, s'enlève-t-il ?
$ErrorActionPreference = 'Continue'; $ProgressPreference = 'SilentlyContinue'
$out = Join-Path $HOME 'sorties'; New-Item -ItemType Directory -Force $out | Out-Null
Start-Transcript (Join-Path $out 'journal.txt') | Out-Null
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
function Titre($t) { Write-Host ''; Write-Host "=== $t  ($(Get-Date -Format HH:mm:ss))" }
function Capture($nom) {
  try { $b = [System.Windows.Forms.SystemInformation]::VirtualScreen; $i = New-Object System.Drawing.Bitmap $b.Width, $b.Height; $g = [System.Drawing.Graphics]::FromImage($i)
    $g.CopyFromScreen($b.Left, $b.Top, 0, 0, $i.Size); $i.Save((Join-Path $out "$nom.png")) } catch { Write-Host "capture $nom impossible : $_" }
}
$V = '1.5.1'; $ici = $PSScriptRoot; $t = 'C:\essai'; New-Item -ItemType Directory -Force $t | Out-Null
Titre 'Le logiciel, tel que la page publique le donne'
Get-CimInstance Win32_OperatingSystem | ForEach-Object { Write-Host "$($_.Caption) $($_.Version) $($_.OSArchitecture)" }
Invoke-WebRequest "https://github.com/kaishouziaux-art/perfect-crop-versions/raw/main/PerfectCrop-$V-installateur-leger.zip" -OutFile "$t\i.zip" -UseBasicParsing
Expand-Archive "$t\i.zip" "$t\i" -Force
Start-Process (Get-ChildItem "$t\i\*.exe")[0].FullName -ArgumentList '/S' -Wait
$app = "$env:LOCALAPPDATA\Programs\Perfect Crop"; Get-ChildItem $app -Recurse -File | ForEach-Object { Write-Host "  $($_.FullName.Substring($app.Length + 1)) $($_.Length)" }
$kit = (Get-ChildItem 'C:\Program Files (x86)\Windows Kits\10\bin\10.*\x64\makeappx.exe' | Sort-Object FullName | Select-Object -Last 1).DirectoryName
Write-Host "outils de Microsoft : $kit"
$nom = 'PerfectCrop.Essai'; $ed = 'CN=Perfect Crop Essai'

Titre 'Un premier paquet, sans la liste des images'
python "$ici\boutique.py" $app "$t\sans.msix" --version $V --nom $nom --editeur $ed --affichage 'Essai' --tuiles "$ici\Assets"
& "$kit\makeappx.exe" unpack /p "$t\sans.msix" /d "$t\sans" /o 2>&1 | Select-Object -Last 6
Write-Host "makeappx unpack : code $LASTEXITCODE"

Titre 'La liste des images, faite par makepri'
New-Item -ItemType Directory -Force "$t\plan\Assets" | Out-Null
Copy-Item "$ici\Assets\*" "$t\plan\Assets"; Copy-Item "$t\sans\AppxManifest.xml" "$t\plan"
& "$kit\makepri.exe" createconfig /cf "$t\config.xml" /dq en-US /pv 10.0.0 /o 2>&1 | Select-Object -Last 3
& "$kit\makepri.exe" new /pr "$t\plan" /cf "$t\config.xml" /mn "$t\plan\AppxManifest.xml" /of "$t\resources.pri" /o 2>&1 | Select-Object -Last 6
Get-ChildItem "$t\*.pri" | ForEach-Object { Write-Host "  $($_.Name) $($_.Length)" }
Copy-Item "$t\resources.pri" $out -ErrorAction SilentlyContinue

Titre 'Le paquet complet'
$x = "$t\perfect-crop.msix"
python "$ici\boutique.py" $app $x --version $V --nom $nom --editeur $ed --affichage 'Essai' --tuiles "$ici\Assets" --pri "$t\resources.pri"
& "$kit\makeappx.exe" unpack /p $x /d "$t\avec" /o 2>&1 | Select-Object -Last 4
Write-Host "makeappx unpack : code $LASTEXITCODE"

Titre 'Signature d''essai, valable sur cette seule machine'
$c = New-SelfSignedCertificate -Type Custom -Subject $ed -KeyUsage DigitalSignature -FriendlyName 'Essai' -CertStoreLocation 'Cert:\CurrentUser\My' -TextExtension @('2.5.29.37={text}1.3.6.1.5.5.7.3.3', '2.5.29.19={text}')
Export-Certificate -Cert $c -FilePath "$t\essai.cer" | Out-Null
Import-Certificate -FilePath "$t\essai.cer" -CertStoreLocation 'Cert:\LocalMachine\TrustedPeople' | Out-Null
& "$kit\signtool.exe" sign /fd SHA256 /sha1 $c.Thumbprint $x 2>&1 | Select-Object -Last 6
Write-Host "signtool : code $LASTEXITCODE"

Titre 'Installation'
try { Add-AppxPackage -Path $x -ErrorAction Stop; Write-Host 'installé' } catch { Write-Host "REFUS : $_"; Get-AppxLog -ErrorAction SilentlyContinue | Select-Object -Last 12 | ForEach-Object { Write-Host "  $($_.Message)" } }
$p = Get-AppxPackage $nom; $p | Format-List Name, Version, PackageFullName, InstallLocation, SignatureKind, Status

Titre 'Démarrage depuis le menu Démarrer'
Copy-Item "$(Split-Path $ici)\essai\plage.jpg" "$t\plage.jpg"
Start-Process "shell:AppsFolder\$($p.PackageFamilyName)!PerfectCrop"
Start-Sleep 25; Capture '1-accueil'
Get-Process perfect-crop -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  en marche : $($_.Path) | $([math]::Round($_.WorkingSet64 / 1MB)) Mo | $($_.MainWindowTitle)" }
Titre 'Ce que Windows propose pour ouvrir un projet et une photo'
cmd /c 'assoc .pcrop' 2>&1; Get-ChildItem 'HKCU:\Software\Classes\.pcrop\OpenWithProgids' -ErrorAction SilentlyContinue | Out-String | Write-Host
(Get-ItemProperty 'HKCU:\Software\Classes\.jpg\OpenWithProgids' -ErrorAction SilentlyContinue).PSObject.Properties | Where-Object { $_.Name -like 'AppX*' } | ForEach-Object { Write-Host "  .jpg : $($_.Name)" }
Titre 'Où il écrit'
Get-ChildItem "$env:LOCALAPPDATA\Packages\$($p.PackageFamilyName)" -Recurse -File -ErrorAction SilentlyContinue | Select-Object -First 25 | ForEach-Object { Write-Host "  $($_.FullName.Substring($env:LOCALAPPDATA.Length)) $($_.Length)" }
Get-ChildItem "$env:LOCALAPPDATA\Perfect Crop" -File -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  hors du paquet : $($_.Name)" }
Get-Process perfect-crop -ErrorAction SilentlyContinue | ForEach-Object { $_.CloseMainWindow() | Out-Null }; Start-Sleep 5
Get-Process perfect-crop -ErrorAction SilentlyContinue | ForEach-Object { Write-Host '  encore en marche après la fermeture' }

Titre 'Le contrôle de Microsoft pour la boutique'
$k = 'C:\Program Files (x86)\Windows Kits\10\App Certification Kit\appcert.exe'
if (Test-Path $k) {
  & $k reset | Out-Null
  $j = Start-Process $k -ArgumentList "test -appxpackagepath `"$x`" -reportoutputpath `"$t\controle.xml`"" -PassThru -NoNewWindow
  if (-not $j.WaitForExit(600000)) { Write-Host 'trop long, arrêté'; $j.Kill() }
  if (Test-Path "$t\controle.xml") { Copy-Item "$t\controle.xml" $out
    [xml]$r = Get-Content "$t\controle.xml"; Write-Host "résultat général : $($r.REPORT.OVERALL_RESULT)"
    $r.SelectNodes('//TEST') | ForEach-Object { Write-Host "  $($_.RESULT.InnerText) | $($_.NAME)"; $_.SelectNodes('MESSAGES/MESSAGE') | ForEach-Object { Write-Host "      $($_.TEXT)" } } }
} else { Write-Host 'absent de cette machine' }

Titre 'Désinstallation'
Remove-AppxPackage $p.PackageFullName; Write-Host "reste : [$(Get-AppxPackage $nom)]"
Stop-Transcript | Out-Null
