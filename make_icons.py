from pathlib import Path
from PIL import Image

out_dir = Path("static/icons")
out_dir.mkdir(parents=True, exist_ok=True)

source_path = Path("source.png")
if not source_path.exists():
    print("Пожалуйста, сохраните скачанную иконку как source.png в корень проекта!")
    exit(1)

sizes = {
    "icon-192.png": (192, 192),
    "icon-512.png": (512, 512),
    "apple-touch-icon.png": (180, 180),
}

img = Image.open(source_path)
for filename, size in sizes.items():
    resized = img.resize(size, Image.Resampling.LANCZOS)
    resized.save(out_dir / filename, format="PNG")
    print(f"Создан файл: {out_dir / filename} ({size[0]}x{size[1]}px)")