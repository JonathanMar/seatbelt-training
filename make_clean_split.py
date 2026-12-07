"""
make_clean_split.py — Gera uma divisão train/valid/test SEM vazamento.

Problema do dataset original (dataset/):
  - O Roboflow gera várias cópias aumentadas da mesma foto (sufixo .rf.<hash>)
    e elas foram parar em splits diferentes → a mesma foto em treino e teste.
  - As exportações seatbelt.v1i.yolov8_03 e _05 são idênticas byte a byte.
  Resultado: as métricas de teste do v1.0.0 estão infladas.

Solução:
  1. Agrupa todas as imagens de dataset/{train,valid,test} pela FOTO ORIGINAL
     (nome sem o prefixo da exportação e sem o sufixo .rf.<hash>).
  2. Remove cópias idênticas byte a byte (mesmo SHA-256 de imagem + label).
  3. Sorteia cada grupo inteiro para um split, de forma determinística
     (SHA-256 do nome do grupo + SEED) — nenhuma foto aparece em dois splits.
  4. train recebe todas as variantes do grupo; valid/test recebem uma única
     imagem por foto original (métrica não pesa fotos repetidas).
  5. Cria dataset_clean/ com hardlinks (sem duplicar espaço em disco) e grava
     a lista de arquivos de cada split em splits/*.txt (versionada no Git).

Uso:
    python make_clean_split.py            # gera dataset_clean/ e splits/
    python make_clean_split.py --check    # só confere se splits/ bate com o dataset
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SRC = BASE_DIR / "dataset"
DST = BASE_DIR / "dataset_clean"
SPLITS_DIR = BASE_DIR / "splits"

SEED = "seatbelt-clean-v1"
RATIOS = (("train", 80), ("valid", 10), ("test", 10))  # percentuais por foto original
IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
NAMES = {0: "person_without_seatbelt", 1: "person_with_seatbelt"}

_EXPORT_PREFIX = re.compile(r"^.*?\.yolov8_\d+_")
_RF_SUFFIX = re.compile(r"\.rf\.[0-9a-f]+$")


def group_key(stem: str) -> str:
    """Nome da foto original: sem prefixo de exportação e sem sufixo .rf.<hash>."""
    return _RF_SUFFIX.sub("", _EXPORT_PREFIX.sub("", stem, count=1))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def assign_split(key: str) -> str:
    bucket = int(hashlib.sha256(f"{SEED}:{key}".encode()).hexdigest(), 16) % 100
    acc = 0
    for name, pct in RATIOS:
        acc += pct
        if bucket < acc:
            return name
    return RATIOS[-1][0]


def collect() -> dict[str, list[tuple[Path, Path]]]:
    """Retorna {grupo: [(imagem, label), ...]} sem cópias idênticas."""
    groups: dict[str, list[tuple[Path, Path]]] = defaultdict(list)
    seen: set[str] = set()
    missing_labels = 0
    for split in ("train", "valid", "test"):
        for img in sorted((SRC / split / "images").iterdir()):
            if img.suffix.lower() not in IMG_EXTS:
                continue  # ignora caches .npy etc.
            lbl = SRC / split / "labels" / f"{img.stem}.txt"
            if not lbl.exists():
                missing_labels += 1
                continue
            digest = sha256(img) + sha256(lbl)
            if digest in seen:
                continue
            seen.add(digest)
            groups[group_key(img.stem)].append((img, lbl))
    if missing_labels:
        print(f"[aviso] {missing_labels} imagens sem label ignoradas", file=sys.stderr)
    return groups


def build_plan(groups: dict[str, list[tuple[Path, Path]]]) -> dict[str, list[tuple[Path, Path]]]:
    plan: dict[str, list[tuple[Path, Path]]] = {name: [] for name, _ in RATIOS}
    for key in sorted(groups):
        split = assign_split(key)
        members = sorted(groups[key], key=lambda p: p[0].name)
        plan[split].extend(members if split == "train" else members[:1])
    return plan


def manifest_lines(items: list[tuple[Path, Path]]) -> list[str]:
    return [str(img.relative_to(SRC)) for img, _ in items]


def write(plan: dict[str, list[tuple[Path, Path]]]) -> None:
    if DST.exists():
        shutil.rmtree(DST)
    SPLITS_DIR.mkdir(exist_ok=True)
    for split, items in plan.items():
        (DST / split / "images").mkdir(parents=True)
        (DST / split / "labels").mkdir(parents=True)
        for img, lbl in items:
            os.link(img, DST / split / "images" / img.name)
            os.link(lbl, DST / split / "labels" / lbl.name)
        (SPLITS_DIR / f"{split}.txt").write_text("\n".join(manifest_lines(items)) + "\n", encoding="utf-8")
    yaml_lines = ["path: .", "train: train/images", "val: valid/images", "test: test/images", "", "nc: 2", "names:"]
    yaml_lines += [f"  {k}: {v}" for k, v in NAMES.items()]
    (DST / "data.yaml").write_text("\n".join(yaml_lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="confere splits/*.txt sem escrever nada")
    args = parser.parse_args()

    groups = collect()
    plan = build_plan(groups)

    for split, items in plan.items():
        n_groups = len({group_key(img.stem) for img, _ in items})
        print(f"{split:5s}: {len(items):5d} imagens | {n_groups:5d} fotos originais")

    split_of = {}
    for split, items in plan.items():
        for img, _ in items:
            k = group_key(img.stem)
            assert split_of.setdefault(k, split) == split, f"vazamento: {k}"
    print("ok: nenhuma foto original aparece em mais de um split")

    if args.check:
        diff = [s for s, items in plan.items()
                if (SPLITS_DIR / f"{s}.txt").read_text(encoding="utf-8").splitlines() != manifest_lines(items)]
        if diff:
            sys.exit(f"splits/ diverge do dataset em: {', '.join(diff)}")
        print("ok: splits/ reproduzido exatamente")
        return

    write(plan)
    print(f"gerado: {DST} e {SPLITS_DIR}/")


if __name__ == "__main__":
    main()
