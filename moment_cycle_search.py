"""Exact directed cycles among equal-moment subsets of integer data."""

from bisect import bisect_left
from itertools import combinations
from typing import Iterable

Faces = tuple[int, ...]
Cycle = tuple[Faces, Faces, Faces]


def moments(faces: Iterable[int]) -> tuple[int, int]:
    """Return the first two integer power sums."""
    total = squares = 0
    for x in faces:
        total += x
        squares += x * x
    return total, squares


def wins(a: Iterable[int], b: Iterable[int]) -> int:
    """Count ordered cross pairs (x, y) for which x > y."""
    right = sorted(b)
    return sum(bisect_left(right, x) for x in a)


def is_cycle(cycle: Cycle, *, max_span: int | None = None) -> bool:
    """Verify distinct equal-size sets, common moments and strict cyclic wins."""
    if len(cycle) != 3:
        return False
    a, b, c = cycle
    k = len(a)
    if not k or len(b) != k or len(c) != k:
        return False
    both = (*a, *b, *c)
    if len(set(both)) != 3*k:
        return False
    if max_span is not None and max(both) - min(both) > max_span:
        return False
    return (moments(a) == moments(b) == moments(c)
            and min(2*wins(a,b), 2*wins(b,c), 2*wins(c,a)) > k*k)


def _mask_wins(a: int, b: int) -> int:
    answer = 0
    while a:
        least = a & -a
        answer += (b & (least - 1)).bit_count()
        a ^= least
    return answer


def _window(xs: list[int], faces: int) -> Cycle | None:
    groups: dict[tuple[int, int], list[tuple[int, Faces]]] = {}
    for ids in combinations(range(len(xs)), faces):
        values = tuple(xs[i] for i in ids)
        bits = sum(1 << i for i in ids)
        groups.setdefault(moments(values), []).append((bits, values))
    for group in groups.values():
        if len(group) < 3:
            continue
        out: list[set[int]] = [set() for _ in group]
        incoming: list[set[int]] = [set() for _ in group]
        for i, (a, _) in enumerate(group):
            for j in range(i+1, len(group)):
                b = group[j][0]
                if a & b:
                    continue
                score = 2*_mask_wins(a,b)
                if score == faces*faces:
                    continue
                x, y = (i,j) if score > faces*faces else (j,i)
                out[x].add(y)
                incoming[y].add(x)
        for i, edges in enumerate(out):
            for j in sorted(edges):
                possible = out[j] & incoming[i]
                if possible:
                    k = min(possible)
                    return group[i][1], group[j][1], group[k][1]
    return None


def find_cycle(values: Iterable[int], faces: int, *, max_span: int | None = None) -> Cycle | None:
    """Find a balanced directed triangle, or return None after exact search.

    The input is treated as a set. With a span limit, only maximal contiguous
    windows in sorted input need to be considered. Runtime is combinatorial.
    """
    if type(faces) is not int or faces <= 0:
        raise ValueError("faces must be a positive integer")
    if max_span is not None and (type(max_span) is not int or max_span < 0):
        raise ValueError("max_span must be a nonnegative integer or None")
    source = list(values)
    if any(type(x) is not int for x in source):
        raise TypeError("values must be integers")
    xs = sorted(set(source))
    if len(xs) < 3*faces:
        return None
    if max_span is None:
        return _window(xs, faces)
    right = 0
    for left, start in enumerate(xs):
        old_right = right
        while right < len(xs) and xs[right] <= start + max_span:
            right += 1
        if right == old_right or right-left < 3*faces:
            continue
        found = _window(xs[left:right], faces)
        if found is not None:
            return found
    return None
