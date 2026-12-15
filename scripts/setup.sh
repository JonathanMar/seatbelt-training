#!/usr/bin/env bash
# Instala o ambiente de Seatbelt Detector no Linux ou no macOS: cria .venv, instala PyTorch e as dependências e baixa os
# pesos da release (conferindo o SHA-256).
#
#   ./scripts/setup.sh                 # PyTorch padrão do pip (no Linux já vem com CUDA)
#   ./scripts/setup.sh --cpu           # PyTorch só CPU (download bem menor; serve para inferência)
#   ./scripts/setup.sh --sem-modelo    # não baixa os pesos
set -euo pipefail
cd "$(dirname "$0")/.."

CPU=0; MODELO=1
for a in "$@"; do
  case "$a" in
    --cpu) CPU=1 ;;
    --sem-modelo) MODELO=0 ;;
    -h|--help) sed -n '2,8p' "$0"; exit 0 ;;
    *) echo "Opção desconhecida: $a (veja --help)" >&2; exit 2 ;;
  esac
done

PY=""
for c in python3.12 python3.11 python3.10 python3.13 python3; do
  if command -v "$c" >/dev/null 2>&1 &&
     "$c" -c 'import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 13) else 1)' 2>/dev/null; then
    PY="$c"; break
  fi
done
if [[ -z "$PY" ]]; then
  echo "Precisa do Python 3.10 a 3.13. Ubuntu/Debian: sudo apt install python3 python3-venv; macOS: brew install python@3.12" >&2
  exit 1
fi
echo "==> Python: $("$PY" --version)"

if [[ ! -x .venv/bin/python ]]; then
  echo "==> Criando .venv"
  "$PY" -m venv .venv || { echo "Falhou. No Ubuntu/Debian: sudo apt install python3-venv" >&2; exit 1; }
fi
VPY=.venv/bin/python
"$VPY" -m pip install -q --upgrade pip

echo "==> Instalando PyTorch"
if [[ "$CPU" == 1 ]]; then
  "$VPY" -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
else
  "$VPY" -m pip install torch torchvision
fi

echo "==> Instalando dependências"
"$VPY" -m pip install -r requirements.txt

if [[ "$MODELO" == 1 ]]; then
  echo "==> Baixando os pesos da release"
  "$VPY" scripts/baixar_modelo.py
fi

GPU=$("$VPY" -c 'import torch; print("sim" if torch.cuda.is_available() else "não")')
cat <<FIM

Pronto. GPU NVIDIA disponível para o PyTorch: $GPU
Ative o ambiente com:  source .venv/bin/activate
Testar numa foto:     yolo predict model=modelos/best.pt source=sua_foto.jpg
Treino e avaliação precisam do dataset: veja o README.
FIM
