"""Testes de scripts/baixar_modelo.py com um servidor HTTP local (sem internet)."""
import functools
import hashlib
import http.server
import importlib.util
import threading
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "baixar_modelo.py"
_spec = importlib.util.spec_from_file_location("baixar_modelo", _SCRIPT)
bm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bm)
ONNX, PT = bm.ARQUIVOS


@pytest.fixture
def release(tmp_path, monkeypatch):
    pasta = tmp_path / "release"
    pasta.mkdir()
    conteudo = {ONNX: b"onnx" * 1000, PT: b"pt" * 1000}
    for nome, dados in conteudo.items():
        (pasta / nome).write_bytes(dados)
    (pasta / "SHA256SUMS.txt").write_text(
        "".join(f"{hashlib.sha256(d).hexdigest()}  {n}\n" for n, d in conteudo.items()), encoding="utf-8")

    class Silencioso(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Silencioso, directory=str(pasta)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setattr(bm, "BASE", f"http://127.0.0.1:{srv.server_address[1]}/")
    monkeypatch.setattr(bm, "HASHES", {n: hashlib.sha256(d).hexdigest() for n, d in conteudo.items()})
    yield pasta
    srv.shutdown()


def test_baixa_confere_e_nao_baixa_de_novo(release, tmp_path, capsys):
    dest = tmp_path / "modelos"
    assert bm.main(["--destino", str(dest)]) == 0
    assert (dest / ONNX).read_bytes() == (release / ONNX).read_bytes()
    assert bm.main(["--destino", str(dest), "--conferir"]) == 0
    capsys.readouterr()
    assert bm.main(["--destino", str(dest), "--somente", ONNX]) == 0
    assert "já estava baixado" in capsys.readouterr().out
    assert not list(dest.glob(".*parcial"))


def test_hash_errado_apaga_e_falha(release, tmp_path):
    (release / ONNX).write_bytes(b"corrompido")             # o SUMS ainda bate com o fixado; o arquivo não
    dest = tmp_path / "modelos"
    assert bm.main(["--destino", str(dest), "--somente", ONNX]) == 1
    assert not (dest / ONNX).exists() and not list(dest.glob(".*parcial"))


def test_conferir_aponta_falta_e_sem_rede(release, tmp_path, monkeypatch):
    assert bm.main(["--destino", str(tmp_path / "vazia"), "--conferir"]) == 1
    monkeypatch.setattr(bm, "BASE", "http://127.0.0.1:9/")
    assert bm.main(["--destino", str(tmp_path / "x")]) == 1


def test_limite_de_tamanho(release, tmp_path, monkeypatch):
    monkeypatch.setattr(bm, "LIMITE", 10)
    assert bm.main(["--destino", str(tmp_path / "m"), "--somente", PT]) == 1


def test_release_com_sums_trocado_nao_baixa_nada(release, tmp_path, monkeypatch, capsys):
    # release adulterada: arquivo e SHA256SUMS trocados juntos. Os hashes fixados no script barram.
    (release / PT).write_bytes(b"pickle malicioso")
    (release / "SHA256SUMS.txt").write_text(f"{hashlib.sha256(b'pickle malicioso').hexdigest()}  {PT}\n",
                                            encoding="utf-8")
    dest = tmp_path / "m"
    assert bm.main(["--destino", str(dest), "--somente", PT]) == 1
    assert "não bate" in capsys.readouterr().err and not (dest / PT).exists()


def test_conferir_funciona_sem_internet(release, tmp_path, monkeypatch):
    dest = tmp_path / "m"
    assert bm.main(["--destino", str(dest)]) == 0
    monkeypatch.setattr(bm, "BASE", "http://127.0.0.1:9/")
    assert bm.main(["--destino", str(dest), "--conferir"]) == 0


def test_hashes_fixados_sao_os_da_release():
    assert set(bm.HASHES) == set(bm.ARQUIVOS) and all(len(h) == 64 for h in bm.HASHES.values())
