# Étapes 3 et 4 — Génère le monde avec Arnis (ré-exécutable)
# Usage : powershell -ExecutionPolicy Bypass -File scripts\arnis\generer.ps1 -Zone test|complet
param(
    [Parameter(Mandatory)][ValidateSet('test','complet','br')][string]$Zone,
    [switch]$Interieurs,
    [switch]$Lidar,           # relevés laser IGN : hauteurs, toits, jardins, arbres (zones <= 16 km²)
    [string]$Suffixe = ''     # pour générer une variante sans écraser l'existant
)
$ErrorActionPreference = 'Stop'
$Racine = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$Arnis  = Join-Path $Racine 'outils\arnis.exe'
$BboxF  = Join-Path $Racine '01_QGIS\BBOX.txt'
if (-not (Test-Path $Arnis)) { throw "arnis.exe manquant : lance INSTALLER.bat" }
if (-not (Test-Path $BboxF)) { throw "BBOX.txt manquant : lance python scripts\qgis\zone.py" }

$Bbox = if ($Zone -eq 'test') { (Select-String -Path $BboxF -Pattern "^test=(.+)$").Matches[0].Groups[1].Value } else { '(contour)' }
$Nom  = @{ test = 'TEST_HAUTE_VILLE'; complet = 'GRANVILLE_4C'; br = 'GRANVILLE_BR_ARNIS' }[$Zone] + $Suffixe
$Sortie = Join-Path $Racine "02_ARNIS\$Nom"
if (Test-Path $Sortie) { throw "$Sortie existe déjà : renomme-le ou sauvegarde-le avant de régénérer." }
New-Item -ItemType Directory -Force $Sortie | Out-Null

$ArgsArnis = @('--scale', '1', '--mode', 'geo-terrain', '--output-dir', $Sortie)
if ($Zone -eq 'br') {
    # Battle royale : 4 communes + mer et plages, sol rempli (pas de trous), maximum de détails
    $ArgsArnis += @('--polygon-file', (Join-Path $Racine '01_QGIS\ZONE_MER.geojson'),
        '--fillground', '--interior', 'true', '--props', 'all', '--signage', 'full',
        '--surface-patches', '--road-detail', 'clean', '--traffic-lights', '--pedestrians',
        '--mob-spawning', 'off', '--spawn-lat', '48.8367', '--spawn-lng', '-1.6050')
} elseif ($Zone -eq 'complet') {
    # Seulement l'intérieur du contour exact des 4 communes ; Arnis en déduit la bbox
    $ArgsArnis += @('--polygon-file', (Join-Path $Racine '01_QGIS\ZONE_4C_EXACTE.geojson'))
} else {
    $ArgsArnis += @('--bbox', $Bbox)
}
if ($Interieurs) { $ArgsArnis += @('--interior', 'true') }
if ($Lidar)      { $ArgsArnis += @('--lidar', 'true') }

Write-Host "Arnis : zone $Zone ($Bbox) -> $Sortie" -ForegroundColor Cyan
$Chrono = [Diagnostics.Stopwatch]::StartNew()
# arnis.exe est une appli fenêtrée : Start-Process -Wait pour attendre la fin
$ArgsTexte = ($ArgsArnis | ForEach-Object { '"' + $_ + '"' }) -join ' '
$P = Start-Process -FilePath $Arnis -ArgumentList $ArgsTexte -NoNewWindow -Wait -PassThru
if ($P.ExitCode -ne 0) { throw "Arnis a échoué (code $($P.ExitCode))" }
$Chrono.Stop()

$Taille = (Get-ChildItem $Sortie -Recurse -File | Measure-Object Length -Sum).Sum / 1MB
Write-Host ("Terminé en {0:hh\:mm\:ss}, monde de {1:N0} Mo" -f $Chrono.Elapsed, $Taille) -ForegroundColor Green
Get-ChildItem $Sortie -Recurse -Filter level.dat | ForEach-Object { Write-Host "Monde : $($_.DirectoryName)" }
