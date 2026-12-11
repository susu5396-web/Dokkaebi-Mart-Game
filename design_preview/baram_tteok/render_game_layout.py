"""Compose the exact runtime PNG layers for a visual placement check."""
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[2] / "4주차/assets/topview/ui"
prefix = "preparation_v2_"
canvas = Image.open(root / f"{prefix}background.png").convert("RGBA")


def layer(name, x, y):
    image = Image.open(root / f"{prefix}{name}.png").convert("RGBA")
    canvas.alpha_composite(image, (x, y))


def centered(name, x, y):
    image = Image.open(root / f"{prefix}{name}.png").convert("RGBA")
    layer(name, round(x - image.width / 2), round(y - image.height / 2))


layer("banner", 339, 4)
centered("title", 734, 113)
layer("gauge", 284, 233)
layer("arc", 0, 0)
layer("target_0", 0, 0)
layer("needle", 724, 314)
layer("pivot", 696, 586)
for i, name in enumerate(("result_success", "result_failure", "result", "result", "result")):
    layer(name, 518 + 90 * i, 678)
layer("button", 424, 773)
centered("space", 734, 830)
canvas.convert("RGB").save(Path(__file__).parent / "runtime_layout_preview.png", quality=95)
