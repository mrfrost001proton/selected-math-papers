"""Exact examples for Papers 13 to 22. Run with Python 3.9+ and SymPy 1.13.1.

Authors
ChatGPT and mrfrost001@protonmail.com

These checks use small explicit inputs. They test examples and identities.
The general arguments appear in the manuscripts.
"""

from collections import deque
from itertools import combinations, product
from math import prod

import sympy as sp


def check(condition):
    if not condition:
        raise ArithmeticError("An exact check failed")


def integral_lattice():
    J = sp.Matrix([[0, 1], [-1, 0]])
    form = sp.diag(J, J)
    S = sp.Matrix([[1, 0, 0, 0], [0, 2, 0, -1],
                   [1, 0, 2, 1], [0, 0, 0, 1]]) / 2
    check(4*S.det() == 1 and S.T*(2*form)*S == form)

    def twist(x, y):
        v = sp.Matrix([x, y])
        return sp.eye(2) + v*v.T*J

    a, b, c = twist(1, 0), twist(0, 1), twist(1, 1)
    expected = [
        [[1, 2, 0, -1], [0, 1, 0, 0], [0, -1, 1, 1], [0, 0, 0, 1]],
        [[0, 2, 0, -1], [-1, 2, -1, -1], [1, -1, 2, 1], [-1, 0, -2, 0]],
        [[1, 0, 0, 0], [-1, 1, -1, 0], [0, 0, 1, 0], [-1, 0, -2, 1]],
    ]
    for (x, y), coefficients in zip([(a, a), (c, b), (b, c)], expected):
        G = S.inv()*sp.diag(x, y)*S
        check(G == sp.Matrix(coefficients))
        check(G.T*form*G == form and (G-sp.eye(4))**2 == sp.zeros(4))
    print("13. Index 4 and three integral symplectic matrices verified.")


def multiply(left, right, modulus):
    a, b, c, d = left
    e, f, g, h = right
    return tuple(x % modulus for x in
                 (a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h))


def monodromy():
    """Enumerate the joint image from the original three loop pairs."""
    identity = (1, 0, 0, 1)
    A, B, C = (1, 1, 0, 1), (1, 0, -1, 1), (0, 1, -1, 2)
    pairs = ((A, A), (C, B), (B, C))
    print("14. Level | one projection | joint order | index")
    for n, wanted in [(2, 6), (3, 3), (4, 12), (5, 1), (6, 18), (8, 12), (12, 36)]:
        seen = {(identity, identity)}
        pending = deque(seen)
        while pending:
            x, y = pending.popleft()
            for a, b in pairs:
                p = (multiply(x, a, n), multiply(y, b, n))
                if p not in seen:
                    seen.add(p)
                    pending.append(p)
        size = n**3
        for prime in sp.factorint(n):
            size = size // prime**2 * (prime**2 - 1)
        check(len({x for x, _ in seen}) == len({y for _, y in seen}) == size)
        check(len(seen) * wanted == size**2)
        print(n, size, len(seen), size**2 // len(seen))


def branches():
    """Direct marked-product columns and the moment formulation over Q."""
    T, u = sp.symbols("T u")
    print("15-16. Quadratic perturbation | ranks for q = 0, 1, 2, 3")
    for perturb, wanted in [(0, [1, 2, 3, 4]), (1, [1, 2, 4, 4])]:
        z = [s*u + perturb*s**3*u**2 for s in range(4)]
        columns = [sp.Poly(prod(T-z[j] for j in range(4) if j != i), T, u)
                   for i in range(4)]
        ranks = []
        for q in range(4):
            rows = [(j, a) for j in range(4) for a in range(q+1)]
            D = sp.Matrix([[col.nth(j, a) for col in columns] for j, a in rows])
            M = sp.Matrix([[sp.expand(y**j).coeff(u, a) for y in z] for j, a in rows])
            check(D.rank() == M.rank() == D.col_join(M).rank())
            ranks.append(D.rank())
        check(ranks == wanted)
        print(perturb, ranks)


def cubic():
    X, Y, z = sp.symbols("X Y z")
    values, quotients = [], []
    for b in (1, 3):
        F = X*Y**2-X**3-X*z**2-b*z**3
        quotients.append(sp.rem(F, z**3, z))
        # Weierstrass data for y^2 = x^3 + x^2 + b^2
        b2, b4, b6, b8 = 4, 0, 4*b*b, 4*b*b
        c4 = b2*b2-24*b4
        disc = -b2*b2*b8-8*b4**3-27*b6**2+9*b2*b4*b6
        check(disc % 7 != 0)
        values.append(c4**3 * pow(disc, -1, 7) % 7)
    check(quotients[0] == quotients[1] and values == [1, 6])
    print("17. Same cubic relation modulo z^3, distinct j in F_7:", values)


def span(vectors):
    result = {0}
    for v in vectors:
        result |= {a ^ v for a in result}
    return frozenset(result)


def isotropic():
    # The rank-four example. Encode a vector in F_2^4 by its four bits.
    def B(x, y):
        return sum(((x >> i) & 1)*((y >> (i ^ 1)) & 1) for i in range(4)) % 2

    vectors = list(range(1, 16))
    spaces = {span(s) for i in range(5) for s in combinations(vectors, i)}
    check(len(spaces) == 67)
    beta = min(4-(len(S).bit_length()-1) for S in spaces
               if not any(B(x, y) for x in S for y in S))
    # With one coefficient coordinate set equal to zero the form vanishes.
    # B(1,2)=1 supplies a nonzero triple on the ambient space.
    check(beta == 2 and B(1, 2) == 1)
    print("18. Rank-four example: mixed codimension 1, data-only codimension", beta)


def matrix_rank(matrix, p):
    a = [list(row) for row in matrix]
    r = 0
    for j in range(len(a[0])):
        pivot = next((i for i in range(r, len(a)) if a[i][j] % p), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        scale = pow(a[r][j], -1, p)
        a[r] = [v*scale % p for v in a[r]]
        for k in range(r+1, len(a)):
            a[k] = [(x-a[k][j]*y) % p for x, y in zip(a[k], a[r])]
        r += 1
    return r


def cocycles():
    T = sp.symbols("T")
    count = 0
    for p, n in [(2, 4), (2, 5), (2, 6), (3, 3), (3, 4), (3, 5)]:
        S = sp.Poly(sum(T**i for i in range(n)), T, modulus=p)
        for tail in product(range(p), repeat=n-1):
            a = (0,) + tail
            A = sp.Poly(sum(v*T**i for i, v in enumerate(a)), T, modulus=p)
            rows = [[sum(a[(i+k) % n]-a[k] for k in range(j))
                     for j in range(n)] for i in range(n)]
            check(matrix_rank(rows, p) == n-1-sp.gcd(A, S).degree())
            count += 1
    print("19. Matrix ranks and polynomial gcds agree for", count, "columns.")


def cut_spaces():
    # First r bits are old coordinates. The next s record local equalities.
    for r, s in product(range(1, 5), repeat=2):
        old = [1 << i for i in range(r)]
        local = [1 << (r+i) for i in range(s)]
        left = span(old+local)
        right = span(local+old)
        check(len(left & right) == 2**(r+s))
        fixed = span(v + (v << r) for v in old)
        check(fixed & span(old) == {0})
        repeated = ((1 << s)-1) << r
        check(span(old+[repeated]) & span([repeated]) == {0, repeated})
    # Two old blocks of two bits each, with one added local row per block.
    # Compare full four-coordinate cuts with the projected descriptions.
    for a, b, c, d in product(range(8), repeat=4):
        E, F = (a, b), tuple((x & 3) | ((x & 4) << 1) for x in (c, d))
        D1, D2 = span(E) & set(range(4)), span(F) & set(range(4))
        check(span(E) & span(F) == D1 & D2)
        check(span([a]) & span((b,)+F) == span([a]) & span([b, *D2]))
    print("20. Bounds and 4096 binary presentations verified.")


def matchgates():
    # Enumerate input assignments, then transform directly in the printed order.
    for w in (1, 2, 3):
        width = 3*w+1
        table = []
        for mask in range(1 << width):
            q = mask & 1
            table.append(int(all(((mask >> (3*i+1+q)) & 1) ==
                                 ((mask >> (3*i+3)) & 1) for i in range(w))))
        for j in range(width):
            for i in range(1 << width):
                if not i & (1 << j):
                    k = i | (1 << j)
                    table[i], table[k] = table[i]+table[k], table[i]-table[k]
        for mask, value in enumerate(table):
            triples = [(mask >> (1+3*i)) & 7 for i in range(w)]
            A = int(all(z in (0, 5) for z in triples))
            B = int(all(z in (0, 6) for z in triples))
            check(value == 4**w*(A+(-1 if mask & 1 else 1)*B))
    print("21. Direct Walsh transforms agree for word lengths 1, 2 and 3.")


def digits():
    count = 0
    for bases in [(3,), (5,), (2, 3), (2, 3, 4), (5, 2, 3), (3, 3, 3)]:
        N, R = prod(bases), prod(bases[:-1])
        for n in range(N//2+1, N):
            tau = R*((n+R-1)//R)-n
            direct = [[] for _ in range(n)]
            for u in range(N):
                place, weight = 1, 0
                for b in bases:
                    weight += (place*((u//place) % b)) % n
                    place *= b
                direct[u % n].append(weight)
            for s, weights in enumerate(direct):
                for h in range(5):
                    rhs = s**h*(1+(s < N-n)) + (s < tau)*((n+s)**h-s**h)
                    check(sum(w**h for w in weights) == rhs)
                    count += 1
    print("22. Closed expression agrees with", count, "direct moment sums.")


if __name__ == "__main__":
    integral_lattice()
    monodromy()
    branches()
    cubic()
    isotropic()
    cocycles()
    cut_spaces()
    matchgates()
    digits()
    print("All finite checks passed.")
