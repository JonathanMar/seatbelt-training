# Instala o ambiente de Seatbelt Detector no Windows: cria .venv, instala PyTorch e as dependências e baixa os pesos da
# release (conferindo o SHA-256).
#
#   .\scripts\setup.ps1                  # PyTorch só CPU (o padrão do pip no Windows)
#   .\scripts\setup.ps1 -Cuda cu124      # PyTorch com CUDA 12.4 (placa NVIDIA)
#   .\scripts\setup.ps1 -SemModelo       # não baixa os pesos
#
# Se o Windows bloquear o script: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned (e abra outra janela).
param(
    [string]$Cuda = "",
    [switch]$SemModelo
)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
$env:PYTHONUTF8 = "1"

function Testar-Python($cmd, $extra) {
    try {
        & $cmd @extra -c "import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 13) else 1)" 2>$null
        return $LASTEXITCODE -eq 0
    } catch { return $false }
}

$py = $null; $pyArgs = @()
foreach ($v in @("3.12", "3.11", "3.10", "3.13")) {
    if ((Get-Command py -ErrorAction SilentlyContinue) -and (Testar-Python "py" @("-$v"))) { $py = "py"; $pyArgs = @("-$v"); break }
}
if (-not $py -and (Testar-Python "python" @())) { $py = "python" }
if (-not $py) {
    Write-Error "Precisa do Python 3.10 a 3.13: instale em https://www.python.org/downloads/ (marque 'Add python.exe to PATH') ou 'winget install Python.Python.3.12'."
}
Write-Host "==> Python: $(& $py @pyArgs --version)"

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "==> Criando .venv"
    & $py @pyArgs -m venv .venv
    if ($LASTEXITCODE -ne 0) { Write-Error "Falha ao criar o .venv." }
}
$vpy = ".venv\Scripts\python.exe"
& $vpy -m pip install -q --upgrade pip

function Rodar { param([string[]]$a) & $vpy @a; if ($LASTEXITCODE -ne 0) { Write-Error "Falhou: python $($a -join ' ')" } }

Write-Host "==> Instalando PyTorch"
if ($Cuda) {
    if ($Cuda -notmatch '^cu\d{3}$') { Write-Error "Use -Cuda no formato cu124 (veja https://pytorch.org/get-started/locally/)." }
    Rodar @("-m", "pip", "install", "torch", "torchvision", "--index-url", "https://download.pytorch.org/whl/$Cuda")
} else {
    Rodar @("-m", "pip", "install", "torch", "torchvision")
}

Write-Host "==> Instalando dependências"
Rodar @("-m", "pip", "install", "-r", "requirements.txt")

if (-not $SemModelo) {
    Write-Host "==> Baixando os pesos da release"
    Rodar @("scripts\baixar_modelo.py")
}

$gpu = & $vpy -c "import torch; print('sim' if torch.cuda.is_available() else 'não')"
Write-Host ""
Write-Host "Pronto. GPU NVIDIA disponível para o PyTorch: $gpu"
Write-Host "Ative o ambiente com:  .\.venv\Scripts\Activate.ps1"
Write-Host "Testar numa foto:     yolo predict model=modelos/best.pt source=sua_foto.jpg"
Write-Host "Treino e avaliação precisam do dataset: veja o README."
