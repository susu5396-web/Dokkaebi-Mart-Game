"""Preserve the green target's painted texture from the approved concept."""
from pathlib import Path
from PIL import Image, ImageFilter

root = Path(__file__).parent
source = Image.open(root / "reference_concept.png").convert("RGBA")
target = source.crop((730, 210, 860, 365))
pixels = target.load()
for y in range(102, 148):
    for x in range(52, 78):
        # The concept's pointer overlaps the target. Borrow nearby rice-cake green.
        sample_x = 45 if x < 65 else 85
        pixels[x, y] = pixels[sample_x, y]

mask = Image.new("L", target.size)
alpha = mask.load()
for y in range(target.height):
    for x in range(target.width):
        r, g, b, _ = pixels[x, y]
        alpha[x, y] = max(0, min(255, (g - r - 18) * 10, (g - b - 30) * 8)) if r < 190 else 0
mask = mask.filter(ImageFilter.GaussianBlur(.55))
target.putalpha(mask)
target.save(root / "target_candidate.png")
