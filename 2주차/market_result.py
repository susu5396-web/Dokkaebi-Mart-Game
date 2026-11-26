"""계산대 검사 안내와 한 판 종료 결과."""
from math import sin, cos, tau
from market_art import box, VIEW_W
from ui_theme import paper, rounded, TEAL
from records import format_time
from grading import format_grade

RESULT_BUTTON = (VIEW_W / 2 - 190, 650, 380, 62)


def draw_result(art, market):
    state = market.state
    if state.outcome is None:
        return
    success = state.outcome == 'success'
    paper((95, 200, VIEW_W - 190, 540), decorated=True)
    art.text(f'스테이지 {market.stage} 완료!' if success else '게임 오버 / 시간 초과', VIEW_W / 2, 265, 48, center=True)
    if success:
        result = state.result
        draw_grade_seal(art, result['grade'], VIEW_W / 2 - 135, 337, market.result_elapsed)
        art.text(f"{result['score']:.1f}점", VIEW_W / 2 + 65, 332, 40, center=True)
        art.text('장보기 평가', VIEW_W / 2 + 65, 371, 22, center=True)
        art.text(f"상품 {result['item_score']:.1f}/80  +  시간 {result['time_score']:.1f}/20",
                 VIEW_W / 2, 402, 28, center=True)
        art.text(f"목록 상품 {result['matched']}/{result['requested']}개 / 초과/목록 밖 {result['extra']}개",
                 VIEW_W / 2, 445, 25, center=True)
        art.text(f'제출 시간 {format_time(state.elapsed_ms)}', VIEW_W / 2, 486, 25, center=True)
        best = market.session.records.best(market.stage, market.session.nickname)
        art.text('내 최고 기록  ' + format_grade(best), VIEW_W / 2, 528, 27, center=True)
        note = market.session.records.error or ('스테이지 2가 열렸습니다!' if market.stage == 1 else '등급 랭킹에 기록했습니다!')
        art.text(note, VIEW_W / 2, 579, 23, center=True, max_width=VIEW_W - 240)
        art.text('등급 기준(점수/정확도): S 90/100%  A 80/90%  B 65/70%  C 45/40%',
                 VIEW_W / 2, 614, 19, center=True, max_width=VIEW_W - 240)
    else:
        art.text('제한 시간 안에 장보기를 마치지 못했어요.', VIEW_W / 2, 407, 30, center=True)
        art.text('랭킹에는 완료한 기록만 등록됩니다.', VIEW_W / 2, 477, 27, center=True)
    rounded(RESULT_BUTTON, TEAL, 14)
    label = '로비로 돌아가기'
    art.text(label + '  [Enter]', VIEW_W / 2, 681, 28, (255, 255, 255), True)


def draw_grade_seal(art, grade, x, y, elapsed):
    """원형 왁스 가장자리와 눌러 찍히는 짧은 도장 효과."""
    palette = {'S': (179, 125, 44), 'A': (160, 62, 58), 'B': (58, 116, 103),
               'C': (74, 102, 148), 'D': (123, 94, 134)}
    color = palette.get(grade, palette['D'])
    dark = tuple(max(0, c - 32) for c in color)
    light = tuple(min(255, c + 38) for c in color)
    t = min(1.0, max(0.0, elapsed) / .38)
    if t < .65:
        scale = 1.65 - .73 * (t / .65)
    else:
        scale = .92 + .08 * ((t - .65) / .35)
    r = 53 * scale
    def disk(cx, cy, radius, fill):
        rounded((cx - radius, cy - radius, radius * 2, radius * 2), fill, round(radius))
    disk(x + 2, y + 5, r + 3, (201, 188, 162))
    for i in range(18):
        angle = tau * i / 18
        disk(x + cos(angle) * r * .86, y + sin(angle) * r * .86, r * .19, dark)
    disk(x, y, r * .96, color)
    disk(x, y, r * .80, light)
    disk(x, y + 1, r * .75, dark)
    disk(x, y + 2, r * .70, color)
    art.text(grade, x + 1, y + 3, round(57 * scale), (255, 236, 187), center=True)
