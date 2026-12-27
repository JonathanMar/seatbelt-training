# Política de segurança

## Versões com suporte

| Versão | Suporte |
|---|---|
| 1.x (release v1.0.0) | sim |

## Como relatar uma vulnerabilidade

**Não abra uma issue pública.** Use o relato privado do GitHub:
[**Security → Report a vulnerability**](https://github.com/JonathanMar/seatbelt-training/security/advisories/new).
A resposta inicial vem em até 7 dias. Pedimos que a falha não seja divulgada antes da correção.

## Escopo

Este repositório contém código de **treino, avaliação e exportação** — não é um serviço em produção. O que interessa:

- Integridade dos pesos distribuídos na release: confira sempre o `SHA256SUMS.txt` (`sha256sum -c SHA256SUMS.txt`).
- Scripts que baixam artefatos (`scripts/baixar_modelo.py`) e processam dados ou imagens de terceiros.
- Dependências (Ultralytics, PyTorch, ONNX Runtime): mantenha-as atualizadas.

Os pesos derivam de modelos da Ultralytics (YOLOv8, AGPL-3.0) e seguem os termos dela.
