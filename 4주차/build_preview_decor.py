"""Crop transparent reference-style flowers for the gameplay preview."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
source = Image.open(ROOT / 'previews/reference_decor_atlas.png').convert('RGBA')
out = ROOT / 'previews/decor'
out.mkdir(parents=True, exist_ok=True)
for (left, right), name in zip(((40, 300), (325, 585), (635, 940), (945, 1254)),
                               ('daisy', 'pot', 'ivy', 'awning')):
    crop = source.crop((left, 500, right, 790))
    bounds = crop.getchannel('A').point(lambda value: 255 if value > 90 else 0).getbbox()
    crop.crop(bounds).save(out / f'{name}.png')
