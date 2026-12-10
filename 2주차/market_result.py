"""Compact stage result overlay centered on the playable world."""
from market_art import SCREEN_H, SCREEN_W, VIEW_W, overlay
from records import format_time


PANEL_W, PANEL_H = 640, 500
PANEL_X = (VIEW_W - PANEL_W) / 2
PANEL_Y = (SCREEN_H - PANEL_H) / 2
RESULT_BUTTON = (PANEL_X + 105, PANEL_Y + 386, 430, 84)
INK = (66, 37, 19)


def draw_result(art, market):
    state = market.state
    if state.outcome is None:
        return

    # Keep the world and HUD visible behind the result and their single outer frame.
    overlay((0, 0, SCREEN_W, SCREEN_H), (66, 39, 17), 105)
    art.draw('week4/topview/ui/result_panel',
             (PANEL_X, PANEL_Y, PANEL_W, PANEL_H), fit=False)

    center_x = VIEW_W / 2
    success = state.outcome == 'success'
    title = f'STAGE {market.stage} CLEAR' if success else 'TIME UP'
    art.text(title, center_x, PANEL_Y + 73, 48, INK, center=True,
             max_width=PANEL_W - 65)

    if success:
        result = state.result
        art.draw('week4/topview/ui/result_medal',
                 (PANEL_X + 95, PANEL_Y + 142, 190, 190), fit=False)
        art.text(result['grade'], PANEL_X + 190, PANEL_Y + 235, 84,
                 (255, 239, 194), center=True)
        art.text(f"{result['score']:.1f}", PANEL_X + 430, PANEL_Y + 220,
                 88, INK, center=True)
        art.text('SCORE', PANEL_X + 430, PANEL_Y + 283,
                 30, INK, center=True)
        time = format_time(state.elapsed_ms)[:5]
        art.text(f"상품 {result['matched']}/{result['requested']}  ·  시간 {time}",
                 center_x, PANEL_Y + 347, 29, INK, center=True,
                 max_width=PANEL_W - 80)
    else:
        art.text('00:00', center_x, PANEL_Y + 235, 82, INK, center=True)
        art.text('시간 종료', center_x, PANEL_Y + 337, 30, INK, center=True)

    art.draw('week4/topview/ui/result_button', RESULT_BUTTON, fit=False)
    art.text('확인  [Enter]', center_x, PANEL_Y + 423, 31,
             (255, 247, 223), center=True)
