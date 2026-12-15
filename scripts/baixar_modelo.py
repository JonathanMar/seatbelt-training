#!/usr/bin/env python3
"""Baixa os pesos da release e confere o SHA-256 (Windows, Linux e macOS; só biblioteca padrão).

Uso:
    python scripts/baixar_modelo.py                 # baixa seatbelt.onnx e best.pt para a pasta modelos/
    python scripts/baixar_modelo.py --destino outra/pasta --somente seatbelt.onnx
    python scripts/baixar_modelo.py --conferir      # só confere o que já está na pasta

Os SHA-256 da versão ficam fixados neste script (o best.pt é um pickle: carregar um arquivo adulterado pode
executar código). O SHA256SUMS.txt da release serve só de conferência cruzada. Um arquivo que não confere é apagado.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

REPO = "JonathanMar/seatbelt-training"
VERSAO = "v1.0.0"
# SHA-256 dos pesos da v1.0.0; mudar a versão exige atualizar estes valores.
HASHES = {
    "seatbelt.onnx": "0b5b8fdfdbcb1b1489f1c9f6c105c1c4e30cd32c27c0679330d113742f3aff81",
    "best.pt": "9f785f9c528df588025aa9e63c4ac98182a734e600710058c0cbdd658739b63b",
}
ARQUIVOS = tuple(HASHES)
# MODELO_BASE_URL serve para espelhos; os hashes fixados continuam valendo.
BASE = os.environ.get("MODELO_BASE_URL", f"https://github.com/{REPO}/releases/download/{VERSAO}/").rstrip("/") + "/"
LIMITE = 300 * 1024 * 1024          # nenhum peso desta release passa disso
RAIZ = Path(__file__).resolve().parent.parent


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def _abrir(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "baixar-modelo/1.0"})
    return urllib.request.urlopen(req, timeout=60)  # URL fixa da release (ou MODELO_BASE_URL)


def ler_hashes() -> dict[str, str]:
    with _abrir(BASE + "SHA256SUMS.txt") as r:
        texto = r.read(64 * 1024).decode("utf-8")
    hashes = {}
    for linha in texto.splitlines():
        partes = linha.split()
        if len(partes) == 2 and len(partes[0]) == 64:
            hashes[partes[1].lstrip("*")] = partes[0].lower()
    return hashes


def baixar(nome: str, esperado: str, destino: Path) -> None:
    alvo = destino / nome
    if alvo.is_file() and sha256(alvo) == esperado:
        print(f"[ok]       {nome} (já estava baixado)")
        return
    print(f"[baixando] {nome}")
    fd, tmp = tempfile.mkstemp(dir=destino, prefix=f".{nome}.", suffix=".parcial")
    try:
        total = 0
        with os.fdopen(fd, "wb") as f, _abrir(BASE + nome) as r:
            while bloco := r.read(1 << 20):
                total += len(bloco)
                if total > LIMITE:
                    raise ValueError("arquivo maior que o esperado")
                f.write(bloco)
        if sha256(Path(tmp)) != esperado:
            raise ValueError("SHA-256 não confere")
        os.replace(tmp, alvo)
        print(f"[ok]       {nome}")
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--destino", type=Path, default=RAIZ / "modelos")
    ap.add_argument("--somente", choices=ARQUIVOS, action="append", help="baixa só este arquivo (repetível)")
    ap.add_argument("--conferir", action="store_true", help="não baixa; só confere os arquivos da pasta")
    a = ap.parse_args(argv)
    nomes = a.somente or list(ARQUIVOS)
    hashes = HASHES
    if not a.conferir:                      # conferir funciona sem internet: usa só os hashes fixados
        try:
            publicados = ler_hashes()
        except (urllib.error.URLError, OSError, UnicodeDecodeError) as e:
            print(f"Não consegui ler o SHA256SUMS.txt da release ({e}). Confira a internet ou baixe pela página:\n"
                  f"  https://github.com/{REPO}/releases/tag/{VERSAO}", file=sys.stderr)
            return 1
        divergentes = [n for n in nomes if publicados.get(n) != HASHES[n]]
        if divergentes:
            print(f"[erro]     o SHA256SUMS.txt da release não bate com os hashes fixados ({', '.join(divergentes)}). "
                  "Nada foi baixado.", file=sys.stderr)
            return 1
    a.destino.mkdir(parents=True, exist_ok=True)
    erros = 0
    for nome in nomes:
        if a.conferir:
            alvo = a.destino / nome
            ok = alvo.is_file() and sha256(alvo) == hashes[nome]
            print(f"[{'ok' if ok else 'falta'}]{' ' * (7 if ok else 4)}{nome}")
            erros += not ok
            continue
        try:
            baixar(nome, hashes[nome], a.destino)
        except (urllib.error.URLError, OSError, ValueError) as e:
            print(f"[erro]     {nome}: {e}", file=sys.stderr)
            erros += 1
    if not erros and not a.conferir:
        print(f"\nPesos prontos em {a.destino}")
    return 1 if erros else 0


if __name__ == "__main__":
    raise SystemExit(main())
