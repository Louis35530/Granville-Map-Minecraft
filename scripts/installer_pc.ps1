# Étape 0 — Préparer le PC (ré-exécutable : ne réinstalle pas ce qui est déjà là)
# Usage, depuis le dossier du projet :
#   powershell -ExecutionPolicy Bypass -File scripts\installer_pc.ps1

$ErrorActionPreference = 'Stop'
$Racine = Split-Path -Parent $PSScriptRoot
$ArnisVersion = 'v3.5.0'
$ArnisSha256  = 'a9941cd043b4b3b70e391d252ec74d416166575651757c591647189d9601bbcd'

function Installer-Winget($Id, $Nom) {
    $deja = winget list --id $Id -e --accept-source-agreements 2>$null | Select-String $Id
    if ($deja) { Write-Host "[OK] $Nom déjà installé" -ForegroundColor Green; return }
    Write-Host "[..] Installation de $Nom" -ForegroundColor Yellow
    winget install --id $Id -e --silent --accept-package-agreements --accept-source-agreements
}

Installer-Winget 'Git.Git'                          'Git for Windows'
Installer-Winget 'EclipseAdoptium.Temurin.25.JDK'   'Java 25 (Temurin)'
Installer-Winget 'OSGeo.QGIS_LTR'                   'QGIS LTR'

# Arnis : uniquement depuis la release GitHub officielle, empreinte vérifiée
$Outils = Join-Path $Racine 'outils'
New-Item -ItemType Directory -Force $Outils | Out-Null
$Exe = Join-Path $Outils 'arnis.exe'
if (-not (Test-Path $Exe)) {
    Write-Host "[..] Téléchargement d'Arnis $ArnisVersion" -ForegroundColor Yellow
    $Url = "https://github.com/louis-e/arnis/releases/download/$ArnisVersion/arnis-windows.exe"
    Invoke-WebRequest -Uri $Url -OutFile $Exe -UseBasicParsing
}
$Hash = (Get-FileHash $Exe -Algorithm SHA256).Hash.ToLower()
if ($Hash -ne $ArnisSha256) {
    Remove-Item $Exe -Confirm:$false
    throw "Empreinte d'arnis.exe incorrecte : fichier supprimé, relance le script."
}
Write-Host "[OK] Arnis $ArnisVersion : $Exe" -ForegroundColor Green

# Dossiers locaux non versionnés
foreach ($d in '00_SOURCES','02_ARNIS','04_SAUVEGARDES') {
    New-Item -ItemType Directory -Force (Join-Path $Racine $d) | Out-Null
}

Write-Host ""
Write-Host "Terminé. Il reste à faire toi-même :" -ForegroundColor Cyan
Write-Host " - lancer Minecraft Java en version 26.3 une fois (launcher officiel)"
Write-Host " - fermer puis rouvrir PowerShell pour que Java 25 soit reconnu (java -version)"
