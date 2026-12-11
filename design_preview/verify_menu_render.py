"""Capture the actual SDL nickname and lobby layouts for visual comparison."""
import ctypes
import sys
from pathlib import Path

from PIL import Image
import pico2d

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '1주차'))
sys.path.insert(0, str(ROOT))
from settings import WIDTH, HEIGHT
from ui import NicknameUI
from lobby import LobbyUI
from session import Session
from grading import evaluate

pico2d.open_canvas(WIDTH, HEIGHT)
canvas = pico2d.open_canvas.__globals__
window = canvas['window']
pico2d.SDL_SetWindowSize(window, 950, 622)
pico2d.SDL_SetWindowPosition(window, 100, 100)
try:
    def capture(name):
        buffer = (ctypes.c_ubyte * (950 * 622 * 4))()
        result = pico2d.SDL_RenderReadPixels(canvas['renderer'], None,
                                               pico2d.SDL_PIXELFORMAT_RGBA32,
                                               buffer, 950 * 4)
        if result != 0:
            raise RuntimeError(pico2d.SDL_GetError())
        Image.frombytes('RGBA', (950, 622), bytes(buffer)).save(ROOT / 'design_preview' / name)

    nickname = NicknameUI()
    nickname.focus(False)
    nickname.draw(-1, -1)
    capture('runtime_nickname.png')
    nickname.value = '바람떡'
    nickname.draw(-1, -1)
    capture('runtime_nickname_filled.png')

    session = Session()
    session.login('바람떡')
    lobby = LobbyUI(session)
    lobby.draw((-1, -1))
    capture('runtime_lobby.png')
    session.records.entries[1]['바람떡'] = evaluate({'x': 1}, {'x': 1}, 15000)
    lobby.draw((-1, -1))
    capture('runtime_lobby_ranked.png')
    session.stage2_unlocked = True
    session.choose_stage(2)
    lobby.ranking_stage = 2
    lobby.draw((-1, -1))
    capture('runtime_lobby_stage2.png')
finally:
    pico2d.close_canvas()
