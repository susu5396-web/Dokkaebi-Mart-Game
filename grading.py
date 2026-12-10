"""장보기 등급 계산. 상품 정확도 80점, 남은 시간 20점."""
GRADE_ORDER = {'S': 0, 'A': 1, 'B': 2, 'C': 3, 'D': 4}


def evaluate(required, inventory, elapsed_ms, time_limit_ms=240000):
    requested = sum(required.values())
    matched = sum(min(count, inventory.get(pid, 0)) for pid, count in required.items())
    extra = sum(max(0, count - required.get(pid, 0)) for pid, count in inventory.items())
    accuracy = matched / max(1, requested + extra)
    item_score = 80 * accuracy
    time_score = 20 * max(0, min(1, 1 - elapsed_ms / time_limit_ms))
    total = item_score + time_score
    grade = 'D'
    for label, threshold, minimum in (('S', 90, 1), ('A', 80, .9), ('B', 65, .7), ('C', 45, .4)):
        if total + 1e-9 >= threshold and accuracy + 1e-9 >= minimum:
            grade = label
            break
    return dict(grade=grade, score=round(total, 2), item_score=round(item_score, 2),
                time_score=round(time_score, 2), accuracy=round(accuracy, 6),
                matched=matched, requested=requested, extra=extra, elapsed_ms=elapsed_ms)


def rank_key(result):
    return (GRADE_ORDER[result['grade']], -result['score'], -result['accuracy'], result['elapsed_ms'])


def format_grade(result):
    return f"{result['grade']} / {result['score']:.1f}점"
