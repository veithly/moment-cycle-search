import random
import unittest
from itertools import combinations

from moment_cycle_search import find_cycle, is_cycle, moments, wins

KNOWN = [[0, 9, 11, 14], [2, 5, 12, 15], [3, 6, 8, 17]]
VALUES = [x for group in KNOWN for x in group]


def brute(xs, k, span=None):
    from collections import defaultdict
    xs = sorted(set(xs))
    d = defaultdict(list)
    for face in combinations(xs, k):
        d[(sum(face), sum(a*a for a in face))].append(face)
    for bucket in d.values():
        for a, b, c in combinations(bucket, 3):
            allv = a+b+c
            if len(set(allv)) != 3*k:
                continue
            if span is not None and max(allv) - min(allv) > span:
                continue
            scores = [sum(x>y for x in u for y in v) for u,v in [(a,b),(b,c),(c,a)]]
            if all(2*s>k*k for s in scores) or all(2*s<k*k for s in scores):
                return True
    return False


class MomentCycleTest(unittest.TestCase):
    def test_known_cycle_and_reverse(self):
        a,b,c = map(tuple, KNOWN)
        self.assertEqual([wins(a,b),wins(b,c),wins(c,a)], [7,7,7])
        self.assertFalse(is_cycle((a,b,c)))
        self.assertTrue(is_cycle((a,c,b)))
        result = find_cycle(VALUES, 4)
        self.assertIsNotNone(result)
        self.assertTrue(is_cycle(result))

    def test_span_boundary(self):
        self.assertIsNone(find_cycle(VALUES, 4, max_span=16))
        self.assertTrue(is_cycle(find_cycle(VALUES, 4, max_span=17), max_span=17))

    def test_affine_and_duplicate_input(self):
        shifted = [1293*x - 10**80 for x in VALUES[::-1]]*2
        expect = find_cycle(VALUES, 4)
        self.assertEqual(find_cycle(shifted, 4), tuple(
            tuple(1293*x - 10**80 for x in u) for u in expect))

    def test_defensive_validation(self):
        for bad in (0, -1, True, 7.2):
            with self.assertRaises(ValueError):
                find_cycle(VALUES, bad)
        for bad in (-1, False, 7.2):
            with self.assertRaises(ValueError):
                find_cycle(VALUES, 4, max_span=bad)
        with self.assertRaises(TypeError):
            find_cycle([1, "2"], 4)
        self.assertFalse(is_cycle(((1, 1), (2, 2), (3, 3))))

    def test_exact_arithmetic(self):
        self.assertEqual(moments(iter([-10**90, 10**90-1])), (-1,10**180+(10**90-1)**2))
        self.assertEqual(wins([1, 2, 1], [-2, 1, 1, 2]), 5)
        self.assertIsNone(find_cycle([1,2,3], 1))

    def test_independent_search(self):
        rng = random.Random(245173)
        positives = 0
        for trial in range(187):
            k = rng.randrange(1,5)
            lst = rng.sample(range(-16,25), rng.randrange(9,18))
            span = rng.choice([None,12,16,17,25,31])
            if trial % 6 == 0:
                k = 4
                base = rng.randrange(-30,31)
                step = rng.randrange(1,5)
                lst = [base + step*x for x in VALUES]
                lst += rng.sample(range(-16,25), rng.randrange(4))
                span = rng.choice([None,17*step,17*step-1])
            expected = brute(lst,k,span)
            actual = find_cycle(lst,k,max_span=span)
            self.assertEqual(actual is not None, expected)
            if actual is not None:
                self.assertTrue(is_cycle(actual,max_span=span))
                positives += 1
        self.assertEqual(positives, 14)
