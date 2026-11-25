"""등급 경계, 시간 기록 마이그레이션과 영구 해금 검증."""
import sys
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / '1주차')]
from grading import evaluate, rank_key
from records import RecordBook
from session import Session


class GradeTests(unittest.TestCase):
    def test_grade_boundaries_and_accuracy_caps(self):
        required = {'milk': 10}
        for quantity, elapsed, grade in ((10, 120000, 'S'), (10, 120010, 'A'),
                                          (9, 0, 'A'), (8, 0, 'B'), (7, 0, 'B'),
                                          (6, 0, 'C'), (4, 0, 'C'), (3, 0, 'D'), (0, 0, 'D')):
            with self.subTest(quantity=quantity, elapsed=elapsed):
                self.assertEqual(evaluate(required, {'milk': quantity}, elapsed)['grade'], grade)
        self.assertEqual(evaluate(required, {}, 0)['score'], 20)
        perfect = evaluate(required, required, 0)
        extras = evaluate(required, {'milk': 11, 'bread': 1}, 0)
        self.assertLess(extras['item_score'], perfect['item_score'])
        self.assertEqual(extras['extra'], 2)
        self.assertEqual(evaluate(required, required, 240000)['time_score'], 0)

    def test_grade_is_ranked_before_total_then_time(self):
        slow_s = evaluate({'a': 10}, {'a': 10}, 120000)
        fast_a = evaluate({'a': 10}, {'a': 9}, 0)
        self.assertLess(rank_key(slow_s), rank_key(fast_a))
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'rankings.json'
            book = RecordBook(path)
            self.assertTrue(book.record(1, '하나', slow_s))
            self.assertFalse(book.record(1, '하나', fast_a))
            book.record(1, '둘', fast_a)
            self.assertEqual([name for name, _ in book.ranking(1)], ['하나', '둘'])
            self.assertEqual(RecordBook(path).best(1, '하나'), slow_s)

    def test_legacy_backup_conversion_and_any_grade_unlock(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'rankings.json'
            original = json.dumps({'1': {'이전': 120000}, '2': {}}, ensure_ascii=False)
            path.write_text(original, encoding='utf-8')
            book = RecordBook(path)
            self.assertEqual(book.best(1, '이전')['grade'], 'S')
            book.record(1, '신규', evaluate({'milk': 2}, {}, 20000))
            self.assertEqual(path.with_suffix('.legacy-time.json').read_text(encoding='utf-8'), original)
            self.assertEqual(json.loads(path.read_text(encoding='utf-8'))['version'], 2)
            session = Session(records=RecordBook(path))
            session.login('신규')
            self.assertTrue(session.stage2_unlocked)
            self.assertEqual(session.records.best(1, '신규')['grade'], 'D')

    def test_corrupt_file_is_not_overwritten(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'rankings.json'
            path.write_text('{broken', encoding='utf-8')
            book = RecordBook(path)
            self.assertTrue(book.error)
            book.record(1, '테스트', evaluate({'milk': 1}, {}, 1))
            self.assertEqual(path.read_text(encoding='utf-8'), '{broken')
