# Changelog

Mudanças relevantes por versão, no formato [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).

## [Não lançado]

### Adicionado

- Instalação em um comando: `scripts/setup.sh` (Linux/macOS) e `scripts/setup.ps1` (Windows), com PyTorch em CPU
  ou CUDA.
- `scripts/baixar_modelo.py`: baixa os pesos da release e confere o SHA-256, sem precisar do `gh`.
- CI: testes, lint e instalação testada no Linux, no Windows e no macOS.
- `CITATION.cff`, `CONTRIBUTING.md`, `CHANGELOG.md`, `.editorconfig`, `.gitattributes`, `.python-version`.

### Alterado

- `seatbelt.onnx` e `SHA256SUMS.txt` publicados na release v1.0.0 (o ONNX é o `best.pt` da mesma release exportado; as saídas coincidem).
- README reescrito: o resultado a citar é o das **47 fotos inéditas** (mAP@50 73,5%); o 82,3% anunciado antes era da
  validação, que tem fotos repetidas do treino. Limitação de câmera elevada, links corrigidos (o repositório se chama
  `seatbelt-training`), arquivo `LICENSE` (MIT) que o README já anunciava.
- `requirements.txt`: `onnxruntime` no lugar de `onnxruntime-gpu` (instala em qualquer sistema), `onnxslim` no
  lugar de `onnxsim` e sem `torchaudio`, que não era usado.

## [1.0.0]

Pesos usados no TCC e no [VisioVia Intelligence](https://github.com/JonathanMar/visiovia-intelligence).

[Não lançado]: https://github.com/JonathanMar/seatbelt-training/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/JonathanMar/seatbelt-training/releases/tag/v1.0.0
