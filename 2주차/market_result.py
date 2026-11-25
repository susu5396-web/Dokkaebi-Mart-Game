"""계산대 검사 안내와 한 판 종료 결과."""
from market_art import box, VIEW_W
from records import format_time
from grading import format_grade

RESULT_BUTTON = (VIEW_W / 2 - 190, 650, 380, 62)


def draw_result(art, market):
    state = market.state
    if state.outcome is None:
        return
    success = state.outcome == 'success'
    box((95, 200, VIEW_W - 190, 540), (92, 132, 167))
    box((100, 205, VIEW_W - 200, 530), (255, 248, 230))
    art.text(f'스테이지 {market.stage} 완료!' if success else '게임 오버 / 시간 초과', VIEW_W / 2, 265, 48, center=True)
    if success:
        result = state.result
        art.text(f"{result['grade']} 등급 / {result['score']:.1f}점", VIEW_W / 2, 340, 48, center=True)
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
    box(RESULT_BUTTON, (60, 111, 184))
    label = '로비로 돌아가기'
    art.text(label + '  [Enter]', VIEW_W / 2, 681, 28, (255, 255, 255), True)
