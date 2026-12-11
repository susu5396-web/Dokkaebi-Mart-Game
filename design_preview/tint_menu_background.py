"""Make restrained celadon variants of the shared menu background and mockups."""
from pathlib import Path

from PIL import Image
import numpy as np


ROOT = Path(__file__).resolve().parent
PAIRS = (
    ("menu_shared_background_v3.png", "menu_shared_background_celadon_subtle.png"),
    ("nickname_celadon_concept.png", "nickname_celadon_subtle.png"),
    ("lobby_celadon_concept.png", "lobby_celadon_subtle.png"),
)


def tint(path_in: Path, path_out: Path) -> None:
    image = Image.open(path_in).convert("RGB")
    rgb = np.asarray(image, dtype=np.float32).copy()
    height, width = rgb.shape[:2]
    yy, xx = np.mgrid[:height, :width]

    # Only the exposed cloth banners; never the foreground UI or wooden beams.
    left = (xx > 90) & (xx < 380) & (yy > 105) & (yy < 280)
    right = (xx > 1260) & (xx < 1460) & (yy > 120) & (yy < 340)
    cloth = left | right
    green = (rgb[..., 1] > rgb[..., 0] * 0.83) & (rgb[..., 1] > rgb[..., 2] * 0.95)
    mask = cloth & green

    # Roughly a third as much shift as the earlier 20% draft.
    strength = 0.30
    target = np.empty_like(rgb)
    target[..., 0] = rgb[..., 0] * 0.86 + 120 * 0.14
    target[..., 1] = rgb[..., 1] * 0.86 + 167 * 0.14
    target[..., 2] = rgb[..., 2] * 0.68 + 164 * 0.32
    rgb[mask] = rgb[mask] * (1 - strength) + target[mask] * strength
    Image.fromarray(np.uint8(np.clip(rgb, 0, 255))).save(path_out)


if __name__ == "__main__":
    for source, destination in PAIRS:
        tint(ROOT / source, ROOT / destination)
