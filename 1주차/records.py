"""닉네임별 스테이지 최고 기록을 로컬 파일에 보관한다."""
import json
import math
import shutil
from grading import evaluate, rank_key, GRADE_ORDER
from pathlib import Path

SAVE_PATH = Path(__file__).resolve().parents[1] / 'save_data' / 'rankings.json'


def format_time(milliseconds):
    minutes, rest = divmod(milliseconds, 60_000)
    seconds, millis = divmod(rest, 1000)
    return f'{minutes:02d}:{seconds:02d}.{millis // 10:02d}'


class RecordBook:
    def __init__(self, path=SAVE_PATH):
        self.path = Path(path)
        self.error = ''
        self.legacy_loaded = False
        self.entries = {1: {}, 2: {}}
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
            data = data.get('stages', data)
            for stage in self.entries:
                for name, result in data[str(stage)].items():
                    if not isinstance(name, str) or not name:
                        continue
                    if type(result) is int and result >= 0:
                        # 구형 완료 기록은 모든 상품을 정확히 제출한 기록이다.
                        result = evaluate({'legacy': 1}, {'legacy': 1}, result)
                        result['legacy'] = True
                        self.legacy_loaded = True
                    if self.valid_result(result):
                        self.entries[stage][name] = result
                    else:
                        raise ValueError('invalid ranking')
        except FileNotFoundError:
            pass
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            self.error = '기록 파일을 읽지 못했습니다. 원본 파일을 확인해 주세요.'

    @staticmethod
    def valid_result(result):
        if not isinstance(result, dict) or result.get('grade') not in GRADE_ORDER:
            return False
        for key, maximum in (('score', 100), ('accuracy', 1), ('item_score', 80), ('time_score', 20)):
            value = result.get(key)
            if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= maximum:
                return False
        return type(result.get('elapsed_ms')) is int and result['elapsed_ms'] >= 0

    def best(self, stage, nickname):
        return self.entries[stage].get(nickname)

    def ranking(self, stage):
        return sorted(self.entries[stage].items(), key=lambda row: (*rank_key(row[1]), row[0]))

    def record(self, stage, nickname, result):
        if not self.valid_result(result):
            raise ValueError('유효한 등급 기록이 필요합니다.')
        previous = self.best(stage, nickname)
        improved = previous is None or rank_key(result) < rank_key(previous)
        if improved:
            self.entries[stage][nickname] = dict(result)
        if self.error:
            return improved
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if self.legacy_loaded and self.path.exists():
                backup = self.path.with_suffix('.legacy-time.json')
                if not backup.exists():
                    shutil.copy2(self.path, backup)
            temporary = self.path.with_suffix('.tmp')
            temporary.write_text(json.dumps({'version': 2, 'stages': self.entries}, ensure_ascii=False, indent=2), encoding='utf-8')
            temporary.replace(self.path)
            self.legacy_loaded = False
        except OSError:
            self.error = '기록 저장 실패: 이번 기록은 게임 종료 시 사라질 수 있습니다.'
        return improved
