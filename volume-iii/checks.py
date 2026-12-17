"""Exact finite checks for Papers 23 and 24. Python 3.9 or later.

Authors
ChatGPT and mrfrost001@protonmail.com

Only the standard library is needed. The calculations illustrate individual
proof steps and finite examples. They do not prove the general theorems.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations, product
from math import prod


def check(condition, message):
    if not condition:
        raise ArithmeticError(message)


def affine_example():
    points = set(product(range(5), repeat=2))
    directions = [(1, 0)] + [(s, 1) for s in range(5)]
    lines = [{(x, y) for x, y in points if (a*x + b*y) % 5 == c}
             for a, b in directions for c in range(5)]
    check(len(set(map(frozenset, lines))) == 30, "Affine line count")
    values = {(x, y): int((x+y) % 5 == 0) - int(x == 0) - int(y == 0)
              for x, y in points}
    # Every possible pair of negative answers leaves different output values.
    count = 0
    for first, second in combinations_with_replacement(lines, 2):
        check(len({values[p] for p in points - first - second}) >= 2,
              "A complement was monochromatic")
        count += 1
    outputs = {}
    for (x, y), value in values.items():
        key = x == 0, y == 0, (x+y) % 5 == 0
        check(outputs.setdefault(key, value) == value, "Three tests insufficient")
    print("23. Affine plane of order 5:", count, "line pairs, exact depth 3.")


def sum_free():
    def direct(n, size):
        return {s for s in combinations(range(n), size)
                if all((x+y) % n not in s for x in s for y in s)}

    print("23. Prime | size | dilates I, J, K | union | direct count")
    for n, expected in [(7, (3, 3, 6, 9)), (13, (6, 3, 12, 21)), (19, (9, 9, 18, 36))]:
        h = (n-1)//6
        size = 2*h
        bases = (set(range(2*h+1, 4*h+1)),
                 {2*h, 4*h+1} | set(range(2*h+2, 4*h)),
                 set(range(2*h, 4*h)))
        orbits = [{tuple(sorted(d*x % n for x in base)) for d in range(1, n)}
                  for base in bases]
        union = set.union(*orbits)
        actual = direct(n, size)
        check(union == actual and not direct(n, size+1), "Extremal sum-free sets")
        counts = tuple(map(len, orbits)) + (len(union),)
        check(counts == expected, "Dilation orbit sizes")
        print(n, size, *counts, len(actual))


def subsets(n):
    for k in range(n+1):
        for I in combinations(range(n), k):
            for J in combinations(range(n), k):
                yield I, J


def determinant(K, I, J):
    # The empty product is 1. The empty matrix has one empty permutation.
    total = Fraction()
    for sigma in permutations(J):
        inversions = sum(a > b for a, b in combinations(sigma, 2))
        total += (-1)**inversions * prod(K[i][j] for i, j in zip(I, sigma))
    return total


def interpolation():
    def vandermonde(values, indices):
        return prod(values[j]-values[i] for i, j in combinations(indices, 2))

    examples = [
        ((0, 2), (0, 3)),
        ((1, 3, 8), (2, 4, 9)),
        ((2, 5, 6, 10), (6, 2, 10, 5)),
        ((-4, -2, 1, 7, 9), (0, -4, 2, 9, 8)),
    ]
    tested = 0
    for a, b in examples:
        all_indices = range(len(a))
        den = [prod(x-y for y in a if x != y) for x in a]
        matrix = [[Fraction(prod(x-b[h] for h in all_indices if h != j), den[i])
                   for j in all_indices] for i, x in enumerate(a)]
        if len(a) == 2:
            check(matrix == [[Fraction(3, 2), 0], [Fraction(-1, 2), 1]],
                  "Coincident-node matrix")
        for I, J in subsets(len(a)):
            k = len(I)
            num = (-1)**(k*(k-1)//2) * vandermonde(a, I) * vandermonde(b, J)
            num *= prod(a[i]-b[h] for i in I for h in all_indices if h not in J)
            expected = Fraction(num, prod(den[i] for i in I))
            check(determinant(matrix, I, J) == expected, "Minor formula")
            tested += 1
    print("24. Direct rational determinants:", tested, "minors including empty ones.")


def repeated_pole():
    # An integer t denotes the point -tP for an infinite-order point P.
    # The entries below come from the individual differences, before cancellation.
    a, b, w, g = (1, 2, 3, 4), (21, 22, 23, 24), 100, 101
    indices = range(4)

    def difference(u, v):
        divisor = Counter([-g, g+w, u+v])
        divisor.subtract([w, u+w, v+w])
        return divisor

    bound = Counter(x+y for x, y in combinations(a, 2))
    bound.update({v+w: 3 for v in b})
    check(len(bound) == 9 and bound[5] == 2 and sum(bound.values()) == 18,
          "Repeated pole or total degree")
    counts = Counter()
    degrees = [0, 6, 11, 15, 18]
    for I, J in subsets(4):
        k = len(I)
        div = Counter()
        for data, chosen in [(a, I), (b, J)]:
            for i, j in combinations(chosen, 2):
                div.update(difference(data[i], data[j]))
        for i in I:
            for h in indices:
                if h not in J:
                    div.update(difference(a[i], b[h]))
                if h != i:
                    div.subtract(difference(a[i], a[h]))
        # Unary minus keeps only the negative coefficients, with reversed signs.
        poles = -div
        check(sum(div.values()) == 0, "Degree of a principal divisor")
        check(sum(poles.values()) == degrees[k], "Pole degree")
        check(not (poles - bound), "Common pole divisor")
        if k == 4:
            check(poles == bound, "Full determinant")
        counts[k] += 1
    check([counts[k] for k in range(5)] == [1, 16, 36, 16, 1], "Minor counts")
    print("24. Pole degrees by size:", degrees)
    print("24. Repeated-pole example: 70 minors, 9 pole locations, total degree 18.")


if __name__ == "__main__":
    affine_example()
    sum_free()
    interpolation()
    repeated_pole()
    print("All checks passed.")
