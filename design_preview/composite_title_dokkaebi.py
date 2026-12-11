"""Place the actual title-screen dokkaebi in the lobby concept cards."""
from pathlib import Path
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent
GAME_ROOT = ROOT.parent
base = Image.open(ROOT / "lobby_cards_blank.png").convert("RGBA")
sprite = Image.open(GAME_ROOT / "1주차/start assets/start-dokkaebi.png").convert("RGBA")

def paste_center(image, center, size):
    image = image.resize(size, Image.Resampling.LANCZOS)
    x = round(center[0] - size[0] / 2)
    y = round(center[1] - size[1] / 2)
    base.alpha_composite(image, (x, y))

# The same sprite used in the title; stage 2 previews it twice under the lock.
paste_center(sprite, (400, 500), (188, 171))
locked = ImageEnhance.Color(sprite).enhance(0.08)
locked = ImageEnhance.Brightness(locked).enhance(0.58)
alpha = locked.getchannel("A").point(lambda value: round(value * 0.56))
locked.putalpha(alpha)
paste_center(locked, (624, 491), (104, 95))
paste_center(locked, (750, 491), (104, 95))

# Restore the original lock over the gap between the two previews.
lock_crop = Image.open(ROOT / "lobby_cards_blank.png").convert("RGBA").crop((650, 467, 721, 551))
base.alpha_composite(lock_crop, (650, 467))

base.convert("RGB").save(ROOT / "lobby_hanok_title_dokkaebi.png")
