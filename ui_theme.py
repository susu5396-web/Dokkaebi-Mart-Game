"""회원증과 장보기 수첩의 공통 색상 및 코드 기반 패널. 좌상단 좌표."""
from math import sqrt
import pico2d as p

PAPER = (255, 251, 237)
MINT = (218, 234, 205)
TEAL = (65, 113, 104)
BORDER = (145, 165, 132)
INK = (40, 61, 83)
MUTED = (92, 108, 100)
BACKGROUND = (233, 238, 218)


def rounded(rect, color, radius=16):
    x, y, w, h = map(round, rect)
    radius = max(0, min(radius, w // 2, h // 2))
    renderer = p.open_canvas.__globals__['renderer']
    p.SDL_SetRenderDrawColor(renderer, *color, 255)
    for row in range(h):
        edge = max(radius - row - .5, row - (h - radius) + .5, 0)
        inset = round(radius - sqrt(max(0, radius * radius - edge * edge)))
        p.SDL_RenderDrawLine(renderer, x + inset, y + row, x + w - inset - 1, y + row)


def tape(x, y, w=46, h=16):
    rounded((x, y, w, h), (221, 234, 240), 2)
    for row in range(0, h, 5):
        for col in range(0, w, 5):
            if (row // 5 + col // 5) % 2 == 0:
                rounded((x + col, y + row, min(5, w-col), min(5, h-row)), (151, 182, 200), 0)


def paper(rect, header=False, decorated=False):
    x, y, w, h = rect
    rounded((x, y + 4, w, h), (202, 212, 188))
    rounded(rect, BORDER)
    rounded((x + 2, y + 2, w - 4, h - 4), PAPER, 14)
    if header:
        rounded((x + 9, y + 9, w - 18, 43), MINT, 10)
    if decorated:
        tape(x + 15, y - 5)
        tape(x + w - 61, y - 5)
