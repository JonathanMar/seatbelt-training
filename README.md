<div align="center">

# 🚗 Seatbelt Detector

### Detecção de ocupantes sem cinto de segurança com YOLOv8n

Código de treino, avaliação e exportação para ONNX do modelo de cinto usado no
**[VisioVia Intelligence](https://github.com/JonathanMar/visiovia-intelligence)**, Trabalho de Conclusão de Curso
em Ciência da Computação no IFSULDEMINAS, Campus Muzambinho.

[![CI](https://github.com/JonathanMar/seatbelt-training/actions/workflows/ci.yml/badge.svg)](https://github.com/JonathanMar/seatbelt-training/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/JonathanMar/seatbelt-training)](https://github.com/JonathanMar/seatbelt-training/releases/latest)
![Python](https://img.shields.io/badge/Python-3.10–3.13-3776AB?logo=python&logoColor=white)
![YOLOv8n](https://img.shields.io/badge/YOLOv8n-Ultralytics-111F68)
![ONNX](https://img.shields.io/badge/ONNX-Runtime-005CED?logo=onnx&logoColor=white)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green)](LICENSE)

[Começar](#começar) · [Resultados](#resultados) · [Treino](#treino) · [Exportação](#exportação-para-onnx) ·
[Como citar](#como-citar) · *English: YOLOv8n seat-belt detector (training, clean-test evaluation and ONNX export).*

</div>

---

## O que é

Um detector de duas classes treinado com a biblioteca Ultralytics:

| ID | Classe | Significado |
|---|---|---|
| 0 | `person_without_seatbelt` | ocupante **sem** cinto (a infração) |
| 1 | `person_with_seatbelt` | ocupante com cinto |

| Item | Detalhe |
|---|---|
| Modelo | YOLOv8n (3,0 M parâmetros, 6,3 MB) |
| Entrada | 640×640 |
| Pesos | [release v1.0.0](https://github.com/JonathanMar/seatbelt-training/releases/tag/v1.0.0): `best.pt` e `seatbelt.onnx`, com `SHA256SUMS.txt` |
| Uso pretendido | câmera **elevada**, vendo o interior do veículo pelo para-brisa |

> **Limitação importante:** o modelo foi treinado com imagens de câmeras elevadas. Ao nível da rua o cinto quase
> nunca aparece, e nos vídeos de campo do TCC o modelo acertou **0 de 3** alertas. Use-o só com a câmera no alto.

## Começar

Precisa do Python 3.10 a 3.13. Os scripts criam o `.venv`, instalam o PyTorch e as dependências e baixam os pesos
da release conferindo o SHA-256.

**Linux / macOS**

```bash
git clone https://github.com/JonathanMar/seatbelt-training.git
cd seatbelt-training
./scripts/setup.sh            # GPU NVIDIA no Linux; use --cpu para um download bem menor
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/JonathanMar/seatbelt-training.git
cd seatbelt-training
.\scripts\setup.ps1           # só CPU; com placa NVIDIA: .\scripts\setup.ps1 -Cuda cu126
.\.venv\Scripts\Activate.ps1
```

Se o Windows bloquear o script, rode `powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1`. Se baixou o
repositório em ZIP, desbloqueie antes: `Get-ChildItem -Recurse | Unblock-File`.

O `git clone` é leve: o **dataset não fica no repositório**, vem da release. Para treinar ou avaliar, baixe o
dataset da [release `dataset-v1.0.0`](https://github.com/JonathanMar/seatbelt-training/releases/tag/dataset-v1.0.0)
e descompacte na raiz (não é necessário só para usar o modelo):

```bash
gh release download dataset-v1.0.0 -R JonathanMar/seatbelt-training
sha256sum -c SHA256SUMS.txt
unzip seatbelt-dataset-v1.0.0.zip -d .      # cria dataset/
```

**Testar numa foto**

```bash
yolo predict model=modelos/best.pt source=sua_foto.jpg         # resultado em runs/detect/predict/
python predict.py --model modelos/best.pt --source sua_foto.jpg  # resumo com o número de ocupantes sem cinto
```

Os pesos também podem ser baixados ou conferidos à parte: `python scripts/baixar_modelo.py` (ou `--conferir`).

O `seatbelt.onnx` é para produção com o ONNX Runtime (como no VisioVia). Evite rodá-lo pelo `yolo predict`: com o PyTorch e
o ONNX Runtime no mesmo processo, a detecção sai, mas o programa pode fechar com erro de memória.

<details>
<summary>Instalação manual (sem os scripts)</summary>

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install torch torchvision        # GPU: veja https://pytorch.org/get-started/locally/
pip install -r requirements.txt
python scripts/baixar_modelo.py
```

</details>

## Resultados

| Conjunto | P | R | mAP@50 | mAP@50-95 |
|---|---|---|---|---|
| Validação usada no treino (fotos repetidas do treino) | 83,1% | 80,5% | 82,3% (inflado) | 45,0% |
| **47 fotos inéditas** (sem cópias do treino) | **78,2%** | **66,7%** | **73,5%** (IC 95% 60,0–85,8) | **40,4%** |

Por classe, nas 47 inéditas: mAP@50 de **80,9% para "sem cinto"** e 66,2% para "com cinto".

**Cite o resultado das 47 fotos inéditas.** A validação serviu para escolher a época e contém fotos que também estão
no treino, com outro nome ou outra aumentação, por isso sai otimista. A lista das fotos e as métricas com intervalo
de confiança estão no VisioVia:
[cinto_v1_ineditas_57.txt](https://github.com/JonathanMar/visiovia-intelligence/blob/main/validacao/cinto_v1_ineditas_57.txt)
(das 57, 10 eram a mesma foto do treino e foram retiradas) e
[cinto_47.json](https://github.com/JonathanMar/visiovia-intelligence/blob/main/validacao/modelos/cinto_47.json).
A ficha completa do modelo está no
[MODEL_CARD do VisioVia](https://github.com/JonathanMar/visiovia-intelligence/blob/main/docs/MODEL_CARD.md).

<p align="center">
  <img src="docs/results/results.png" width="90%" alt="Curvas de perda e métricas ao longo do treino"><br>
  <img src="docs/results/confusion_matrix_normalized.png" width="45%" alt="Matriz de confusão normalizada na validação">
  <img src="docs/results/BoxPR_curve.png" width="45%" alt="Curva precisão-revocação na validação">
</p>

As figuras são da validação do treino (otimista, como explicado acima).

## Dataset

Bases públicas mescladas, com câmeras elevadas e vista pelo para-brisa, no formato YOLO (um `.txt` por imagem,
`<classe> <cx> <cy> <w> <h>` normalizados). As imagens pertencem aos respectivos autores.

O dataset é distribuído pela [release `dataset-v1.0.0`](https://github.com/JonathanMar/seatbelt-training/releases/tag/dataset-v1.0.0):
`seatbelt-dataset-v1.0.0.zip` (131 MB), com `SHA256SUMS.txt` para conferência. Descompacte na raiz para criar `dataset/`.

| Split | Imagens | Rótulos |
|---|---|---|
| Treino | 2.920 | 2.920 |
| Validação | 555 | 555 |
| Teste | 306 | 306 |

```text
dataset/
├── data.yaml
├── train/{images,labels}/
├── valid/{images,labels}/
└── test/{images,labels}/
```

O `config.py` gera `dataset/_data_resolved.yaml` com o caminho absoluto em cada execução (o Ultralytics resolve o
`path:` do YAML a partir da pasta atual, não da pasta do arquivo).

O cache de disco do Ultralytics (`*.npy`, ao lado das imagens) é **regenerado automaticamente** no primeiro treino
ou validação e não faz parte do dataset distribuído.

## Treino

```bash
python train.py          # hiperparâmetros em config.py; melhor modelo em runs/detect/seatbelt_yolov8n/weights/best.pt
python validate.py --split test --model runs/detect/seatbelt_yolov8n/weights/best.pt
python benchmark.py      # procura o maior batch que cabe na sua GPU
```

| Parâmetro | Valor da v1.0.0 |
|---|---|
| Modelo base | `yolov8n.pt` (COCO) |
| Épocas | 150, paciência 30 (parou na 74; melhor época 44) |
| Batch / imagem | 16 / 640 |
| Otimizador | AdamW, lr0 1e-3, lrf 0,01, cosseno, warmup 3 épocas |
| Aumentação | mosaic 1,0, mixup 0,1, copy-paste 0,1, HSV, rotação 5°, escala 0,5, flip horizontal |
| Seed | 42 |
| Hardware | NVIDIA RTX 2060 SUPER (7,6 GB); cerca de 1 h 13 min |

`WORKERS = 0` em `config.py` contorna uma falha do `pin_memory` com PyTorch 2.11 e CUDA 13 no Linux; com outro
driver, teste 4 ou 8.

## Exportação para ONNX

```bash
python export_onnx.py --model runs/detect/seatbelt_yolov8n/weights/best.pt --imgsz 640 --opset 17
```

O `seatbelt.onnx` da release foi exportado do `best.pt` da mesma release; as saídas dos dois coincidem.

| | Valor |
|---|---|
| Entrada | `images` `[1, 3, 640, 640]`, RGB, 0–1, letterbox com pad 114 |
| Saída | `output0` `[1, 6, 8400]` = `cx, cy, w, h, score_sem_cinto, score_com_cinto` (pixels da entrada) |
| Pós-processamento | limiar de confiança (0,40 no VisioVia) + NMS, fora do grafo |

Para usar no VisioVia, o arquivo entra como `models_local/seatbelt.onnx`; outros detectores podem ser acoplados
sem mudar o código, como explica o
[NOVOS_MODELOS.md](https://github.com/JonathanMar/visiovia-intelligence/blob/main/docs/NOVOS_MODELOS.md).

## Estrutura

```text
seatbelt-training/
├── config.py               # hiperparâmetros e caminhos
├── train.py                # treino
├── validate.py             # métricas em val ou test
├── predict.py              # inferência em imagem, vídeo, pasta ou webcam
├── export_onnx.py          # exportação para ONNX
├── benchmark.py            # maior batch seguro na GPU
├── scripts/
│   ├── setup.sh, setup.ps1   # instalação no Linux/macOS e no Windows
│   └── baixar_modelo.py      # baixa os pesos da release e confere o SHA-256
├── tests/                  # testes (pytest)
├── dataset/                # imagens e rótulos (formato YOLO)
└── docs/results/           # curvas e matriz de confusão da v1.0.0
```

## Projetos relacionados

- [VisioVia Intelligence](https://github.com/JonathanMar/visiovia-intelligence): a plataforma que usa este modelo,
  com a [monografia, os slides e os dados da pesquisa](https://github.com/JonathanMar/visiovia-intelligence/tree/main/docs/tcc).
- [helmet-detect](https://github.com/JonathanMar/helmet-detect): o detector de capacete (YOLO11s) do mesmo trabalho.

## Contribuir

Veja o [CONTRIBUTING.md](CONTRIBUTING.md). Mudanças por versão no [CHANGELOG.md](CHANGELOG.md).

## Como citar

Use o botão **"Cite this repository"** do GitHub ou o [CITATION.cff](CITATION.cff). A citação preferida é a da
monografia do TCC.

## Licença

Código sob a licença [MIT](LICENSE). Os pesos derivam de modelos pré-treinados da Ultralytics (YOLOv8, AGPL-3.0) e
seguem os termos dela. As imagens do dataset pertencem aos respectivos autores.
