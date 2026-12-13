"""Keep the same stage artwork when the leaderboard has live rows."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ASSETS = Path(__file__).resolve().parents[1] / 'assets/menu'
rows = Image.open(ASSETS / 'lobby_rank_rows.png').convert('RGB')
locked = Image.open(ASSETS / 'lobby_stage1.png').convert('RGB')
status = Image.new('L', rows.size)
ImageDraw.Draw(status).rectangle((569, 668, 803, 725), fill=255)
rows = Image.composite(locked, rows, status.filter(ImageFilter.GaussianBlur(3)))
rows.save(ASSETS / 'lobby_rank_rows.png')
for stem in ('lobby_stage2_unlocked', 'lobby_stage2_selected'):
    stage = Image.open(ASSETS / f'{stem}.png').convert('RGB')
    mask = Image.new('L', stage.size)
    draw = ImageDraw.Draw(mask)
    draw.rectangle((923, 442, 1337, 687), fill=255)
    draw.rectangle((1170, 701, 1301, 745), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(5))
    Image.composite(rows, stage, mask).save(ASSETS / f'{stem}_rows.png')
