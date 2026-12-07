# Script original de fusão das 5 exportações Roboflow (vindo do Drive do TCC).
# Mapeia as classes de cada fonte para person_without_seatbelt(0)/person_with_seatbelt(1);
# "violated" = sem cinto. Caminho ROOT abaixo é do ambiente original (Windows).

from pathlib import Path
import shutil
import yaml
from collections import defaultdict

ROOT = Path(r"C:\Users\16222216641\Downloads\descompactados")
OUTPUT = ROOT / "seatbelt_merged"

FINAL_CLASSES = [
    "person_without_seatbelt",
    "person_with_seatbelt",
]

CLASS_MAP = {
    "no seatbelt": "person_without_seatbelt",
    "noseatbelt": "person_without_seatbelt",
    "person_no_seatbelt": "person_without_seatbelt",
    "violated": "person_without_seatbelt",

    "seatbelt": "person_with_seatbelt",
    "seat belt": "person_with_seatbelt",
    "person_seatbelt": "person_with_seatbelt",
    "non-violated": "person_with_seatbelt",
}

FINAL_CLASS_TO_ID = {
    name: idx
    for idx, name in enumerate(FINAL_CLASSES)
}

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

for split in ("train", "valid", "test"):
    (OUTPUT / split / "images").mkdir(parents=True, exist_ok=True)
    (OUTPUT / split / "labels").mkdir(parents=True, exist_ok=True)

stats = defaultdict(int)

for dataset_dir in ROOT.iterdir():

    if not dataset_dir.is_dir():
        continue

    if dataset_dir.name == OUTPUT.name:
        continue

    yaml_file = dataset_dir / "data.yaml"

    if not yaml_file.exists():
        print(f"[SKIP] {dataset_dir.name} sem data.yaml")
        continue

    print(f"\nProcessando: {dataset_dir.name}")

    with open(yaml_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    names = data["names"]

    if isinstance(names, dict):
        names = [names[i] for i in sorted(names)]

    dataset_map = {}

    for idx, cls in enumerate(names):
        normalized = cls.strip().lower()

        if normalized not in CLASS_MAP:
            print(f"Classe desconhecida: {cls}")
            continue

        final_name = CLASS_MAP[normalized]
        dataset_map[idx] = FINAL_CLASS_TO_ID[final_name]

    for split in ("train", "valid", "test"):

        src_images = dataset_dir / split / "images"
        src_labels = dataset_dir / split / "labels"

        if not src_images.exists():
            continue

        for image_path in src_images.iterdir():

            if image_path.suffix.lower() not in IMAGE_EXTS:
                continue

            stem = image_path.stem
            label_path = src_labels / f"{stem}.txt"

            if not label_path.exists():
                continue

            new_stem = f"{dataset_dir.name}_{stem}"

            dst_image = (
                OUTPUT
                / split
                / "images"
                / f"{new_stem}{image_path.suffix}"
            )

            dst_label = (
                OUTPUT
                / split
                / "labels"
                / f"{new_stem}.txt"
            )

            shutil.copy2(image_path, dst_image)

            new_lines = []

            with open(label_path, "r") as f:
                for line in f:

                    line = line.strip()

                    if not line:
                        continue

                    parts = line.split()

                    old_cls = int(parts[0])

                    if old_cls not in dataset_map:
                        continue

                    new_cls = dataset_map[old_cls]
                    parts[0] = str(new_cls)

                    new_lines.append(" ".join(parts))

            if not new_lines:
                dst_image.unlink(missing_ok=True)
                continue

            with open(dst_label, "w") as f:
                f.write("\n".join(new_lines))

            stats[split] += 1

yaml_data = {
    "path": str(OUTPUT),
    "train": "train/images",
    "val": "valid/images",
    "test": "test/images",
    "names": {
        0: "person_without_seatbelt",
        1: "person_with_seatbelt",
    },
}

with open(OUTPUT / "data.yaml", "w", encoding="utf-8") as f:
    yaml.dump(
        yaml_data,
        f,
        allow_unicode=True,
        sort_keys=False,
    )

print("\n===== CONCLUÍDO =====")
print(f"Train: {stats['train']}")
print(f"Valid: {stats['valid']}")
print(f"Test : {stats['test']}")
print(f"\nDataset final: {OUTPUT}")