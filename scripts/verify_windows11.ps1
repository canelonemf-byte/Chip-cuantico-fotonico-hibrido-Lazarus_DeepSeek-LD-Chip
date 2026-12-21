<#
.SYNOPSIS
    Script de verificacion completa para Windows 11 - Proyecto LD-Chip.
.DESCRIPTION
    Configura codificacion UTF-8 en consola PowerShell, posiciona la ruta en la raiz
    del repositorio, detecta Python 3, verifica dependencias, ejecuta la auditoria
    pre-commit, las pruebas unitarias (unittest) y las simulaciones del LD-Chip.
#>

$ErrorActionPreference = "Stop"

# Posicionar en la raiz del repositorio independientemente de donde se ejecute
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

# Forzar UTF-8 en PowerShell y Python para evitar errores cp1252
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"

Write-Host "==========================================================================" -ForegroundColor Cyan
Write-Host " VERIFICACION COMPLETA EN WINDOWS 11 - PROYECTO LD-CHIP" -ForegroundColor Cyan
Write-Host " Ruta del repositorio: $RepoRoot" -ForegroundColor Cyan
Write-Host "==========================================================================" -ForegroundColor Cyan

# 1. Detectar comando de Python valido en Windows 11
$pyCmd = $null
foreach ($candidate in @("python", "python3", "py")) {
    try {
        $ver = & $candidate --version 2>&1
        if ($LASTEXITCODE -eq 0 -and $ver -match "Python 3\.") {
            $pyCmd = $candidate
            Write-Host "[OK] Interprete detectado ($candidate): $ver" -ForegroundColor Green
            break
        }
    } catch {
        continue
    }
}

if (-not $pyCmd) {
    Write-Host "[ERROR] No se encontro Python 3 en el PATH de Windows 11." -ForegroundColor Red
    Write-Host "Instala Python 3.11+ desde https://www.python.org/downloads/ o Microsoft Store." -ForegroundColor Yellow
    exit 1
}

# 2. Verificar NumPy
Write-Host "`n[1/5] Verificando dependencia numpy..." -ForegroundColor Yellow
& $pyCmd -c "import numpy; print('numpy ' + numpy.__version__)"
if ($LASTEXITCODE -ne 0) {
    Write-Host "[AVISO] numpy no esta instalado. Instalando con pip..." -ForegroundColor Yellow
    & $pyCmd -m pip install numpy
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

# 3. Auditoria pre-commit
Write-Host "`n[2/5] Ejecutando auditoria pre-commit (BOT-GITHUB-05 + SUB-ORQ-AUDIT)..." -ForegroundColor Yellow
& $pyCmd src/bots/repo_auditor.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# 4. Pruebas unitarias
Write-Host "`n[3/5] Ejecutando pruebas unitarias (unittest)..." -ForegroundColor Yellow
& $pyCmd -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# 5. Simulaciones del LD-Chip
Write-Host "`n[4/5] Ejecutando simulaciones del LD-Chip..." -ForegroundColor Yellow
& $pyCmd artifacts_ld_chip/simulations/test_ld_chip_simulation.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& $pyCmd artifacts_ld_chip/simulations/test_dqnn_stress_simulation.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& $pyCmd artifacts_ld_chip/simulations/test_dl_optimization.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "`n[5/5] Verificando estado de Git..." -ForegroundColor Yellow
if (Get-Command git -ErrorAction SilentlyContinue) {
    git status -s
} else {
    Write-Host "[AVISO] git no encontrado en PATH." -ForegroundColor DarkYellow
}

Write-Host "`n==========================================================================" -ForegroundColor Green
Write-Host " TODAS LAS PRUEBAS DE WINDOWS 11 HAN FINALIZADO CON EXITO (PASS)." -ForegroundColor Green
Write-Host "==========================================================================" -ForegroundColor Green
