# Moment Cycle Search

Find three disjoint subsets of a finite integer support with the same size,
sum, and sum of squares. Each subset must win a strict majority of pairwise
comparisons against the next one cyclically. Supply an optional span bound
on their combined values. The computation uses exact integers.

```py
>>> from moment_cycle_search import find_cycle, is_cycle
>>> points = [0, 2, 3, 5, 6, 8, 9, 11, 12, 14, 15, 17]
>>> result = find_cycle(points, 4, max_span=17)
>>> is_cycle(result, max_span=17)
True
>>> find_cycle(points, 4, max_span=16) is None
True

```

Duplicate input points are treated as one support value. Use small finite
supports: there are as many candidate subsets as the binomial coefficient
of the local support size and subset size. The search groups subsets by
integer moments before checking disjointness and counting a directed
three-cycle. With a span bound, it searches just the maximal sorted
windows. Returning `None` establishes nonexistence only on the supplied
finite support and span.

Python 3.10+, standard library only. Test with `python -m unittest` and
`python -m doctest README.md moment_cycle_search.py`. MIT license.
