# Como contribuir

Obrigado pelo interesse! Este repositório tem o treino do detector de cinto de segurança usado no
[VisioVia Intelligence](https://github.com/JonathanMar/visiovia-intelligence). Issues e pull requests são bem-vindos,
em português ou inglês.

## Ambiente

```bash
./scripts/setup.sh --cpu            # Linux/macOS (sem --cpu para usar a GPU)
.\scripts\setup.ps1                 # Windows (-Cuda cu126 para usar a GPU)
.venv/bin/python -m pip install -r requirements-dev.txt    # Windows: .venv\Scripts\python
.venv/bin/python -m pytest
```

## Antes de abrir o pull request

- Rode `python -m pytest` e `python -m ruff check scripts tests`.
- Ao publicar números novos, diga em qual conjunto foram medidos. Use fotos **inéditas**, sem cópias do treino
  (como as 47 do VisioVia, citadas no README); números de validação servem para escolher a época e saem otimistas.
- Não versione pesos (`*.pt`, `*.onnx`): os pesos vão para a release, com o SHA-256 no
  `SHA256SUMS.txt`.
- Um modelo novo pode ser acoplado ao VisioVia sem mudar o código dele: veja
  [NOVOS_MODELOS.md](https://github.com/JonathanMar/visiovia-intelligence/blob/main/docs/NOVOS_MODELOS.md).

## Publicar uma versão dos pesos

1. Treine, avalie em fotos inéditas e exporte (`python train.py`, depois a exportação para ONNX).
2. Crie a release `vX.Y.Z` com os pesos e o `SHA256SUMS.txt` (`sha256sum best.pt seatbelt.onnx > SHA256SUMS.txt`).
3. Atualize `VERSAO` em `scripts/baixar_modelo.py`, o README e o CHANGELOG.

Ao participar, siga o [código de conduta](https://github.com/JonathanMar/visiovia-intelligence/blob/main/CODE_OF_CONDUCT.md)
do projeto principal.
