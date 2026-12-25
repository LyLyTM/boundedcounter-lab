"""Exact small-scale study of bounded one-counter reachability.

Problem (from the abstract of arXiv:2612.41091): given a natural number B,
an initial value x in [0, B], a target y in [0, B] and transitions
t_1, ..., t_n in [-B, B], can y be reached from x by repeatedly adding
transitions while never leaving the interval [0, B]?

The lab computes exact reachable sets, distances, strongly connected
components, censuses over all transition subsets, ablations (dropping a
bound, one-sided transitions, symmetric closure), minimal detour heights
and a small two-counter (2-VAS box) comparison.  Pure standard library.
"""

from collections import deque
from fractions import Fraction
from itertools import combinations
from math import gcd


def _check(B, transitions):
    if B < 0:
        raise ValueError("B must be >= 0")
    T = tuple(sorted(set(transitions)))
    for t in T:
        if not -B <= t <= B:
            raise ValueError("transition outside [-B, B]")
    return T


def step_mask(B, transitions, mask):
    """One BFS layer: apply every transition to every set bit of mask."""
    full = (1 << (B + 1)) - 1
    out = 0
    for t in transitions:
        if t > 0:
            out |= (mask << t) & full
        elif t < 0:
            out |= mask >> (-t)
        else:
            out |= mask
    return out & full


def reachable_mask(B, transitions, x):
    """Bitmask of values reachable from x (bit v set iff v reachable)."""
    T = _check(B, transitions)
    if not 0 <= x <= B:
        raise ValueError("x outside [0, B]")
    seen = 1 << x
    frontier = seen
    while frontier:
        frontier = step_mask(B, T, frontier) & ~seen
        seen |= frontier
    return seen


def reachable_set(B, transitions, x):
    mask = reachable_mask(B, transitions, x)
    return {v for v in range(B + 1) if mask >> v & 1}


def distances(B, transitions, x):
    """Shortest witness length from x to each value; -1 if unreachable."""
    T = _check(B, transitions)
    if not 0 <= x <= B:
        raise ValueError("x outside [0, B]")
    dist = [-1] * (B + 1)
    dist[x] = 0
    frontier = 1 << x
    seen = frontier
    d = 0
    while frontier:
        frontier = step_mask(B, T, frontier) & ~seen
        d += 1
        m = frontier
        while m:
            low = m & -m
            dist[low.bit_length() - 1] = d
            m ^= low
        seen |= frontier
    return dist


def shortest_path(B, transitions, x, y):
    """One shortest transition sequence from x to y, or None."""
    T = _check(B, transitions)
    if not (0 <= x <= B and 0 <= y <= B):
        raise ValueError("endpoint outside [0, B]")
    parent = {x: None}
    queue = deque([x])
    while queue:
        v = queue.popleft()
        if v == y:
            break
        for t in T:
            w = v + t
            if 0 <= w <= B and w not in parent:
                parent[w] = (v, t)
                queue.append(w)
    if y not in parent:
        return None
    path = []
    v = y
    while parent[v] is not None:
        v, t = parent[v][0], parent[v][1]
        path.append(t)
    return path[::-1]


def reachability_matrix(B, transitions):
    """rows[x] = reachable mask from x."""
    return [reachable_mask(B, transitions, x) for x in range(B + 1)]


def strongly_connected(B, transitions):
    # Every pair is connected iff 0 reaches everyone and everyone
    # reaches 0; the second condition is reachability from 0 in the
    # reversed graph, whose transitions are the negations.
    T = _check(B, transitions)
    full = (1 << (B + 1)) - 1
    return (reachable_mask(B, T, 0) == full
            and reachable_mask(B, tuple(-t for t in T), 0) == full)


def sccs(B, transitions):
    """Strongly connected components (list of frozensets), via reachability."""
    rows = reachability_matrix(B, transitions)
    remaining = set(range(B + 1))
    comps = []
    while remaining:
        v = min(remaining)
        comp = frozenset(
            w for w in remaining
            if (rows[v] >> w) & 1 and (rows[w] >> v) & 1
        )
        comps.append(comp)
        remaining -= comp
    return comps


def diameter(B, transitions):
    """Max finite shortest-path length over all ordered pairs."""
    best = 0
    for x in range(B + 1):
        best = max(best, max(distances(B, transitions, x)))
    return best


def transition_gcd(transitions):
    g = 0
    for t in transitions:
        g = gcd(g, abs(t))
    return g


def min_steps(transitions):
    """(smallest positive transition, smallest |negative transition|).

    Either entry is None when that sign is absent.
    """
    pos = [t for t in transitions if t > 0]
    neg = [-t for t in transitions if t < 0]
    return (min(pos) if pos else None, min(neg) if neg else None)


def sc_criterion(B, transitions):
    """Candidate criterion: both signs, gcd 1, min_pos + min_neg <= B + 1."""
    a, b = min_steps(transitions)
    if a is None or b is None:
        return False
    return transition_gcd(transitions) == 1 and a + b <= B + 1


def all_transition_subsets(B):
    vals = [t for t in range(-B, B + 1) if t]
    for r in range(len(vals) + 1):
        yield from combinations(vals, r)


def mobius(n):
    if n == 1:
        return 1
    p = 2
    factors = 0
    m = n
    while p * p <= m:
        if m % p == 0:
            if m % (p * p) == 0:
                return 0
            factors += 1
            m //= p
        p += 1 if p == 2 else 2
    if m > 1:
        factors += 1
    return -1 if factors % 2 else 1


def count_sc_formula(B):
    """Count subsets satisfying sc_criterion, by Mobius inversion.

    For a fixed pair (a, b) of minima with a + b <= B + 1, the positive
    part must contain a and avoid 1..a-1 (2^(B-a) choices), likewise the
    negative part (2^(B-b) choices); gcd exactly 1 is extracted by
    Mobius inversion over common divisors d of all chosen transitions,
    which forces d | a and d | b.
    """
    total = 0
    for a in range(1, B + 1):
        for b in range(1, B + 1):
            if a + b > B + 1:
                continue
            g = gcd(a, b)
            for d in range(1, g + 1):
                if g % d:
                    continue
                # All transitions divisible by d, minima exactly a and b:
                # positive choices are subsets of the multiples of d in
                # [a, B] containing a; likewise for the negative side.
                pos = 1 << (B // d - a // d)
                neg = 1 << (B // d - b // d)
                total += mobius(d) * pos * neg
    return total


def reachable_unbounded(transitions, x, y):
    """No bounds at all (the integers): reachable iff gcd divides y - x."""
    g = transition_gcd(transitions)
    if g == 0:
        return x == y
    return (y - x) % g == 0


def semigroup_gaps(positive_transitions):
    """Frobenius coin problem: gaps of the semigroup generated by the
    positive transitions (Dijkstra modulo the smallest generator).

    Returns (gaps, frobenius_number) when gcd is 1; the Frobenius number
    is the largest integer not representable (-1 if there are no gaps).
    Raises ValueError if gcd != 1 (infinitely many gaps).
    """
    gens = sorted({t for t in positive_transitions if t > 0})
    if not gens or transition_gcd(gens) != 1:
        raise ValueError("need positive transitions with gcd 1")
    m = gens[0]
    INF = float("inf")
    dist = [INF] * m
    dist[0] = 0
    # Dijkstra on residues; edge weights are the generators.
    import heapq

    heap = [(0, 0)]
    while heap:
        d, r = heapq.heappop(heap)
        if d != dist[r]:
            continue
        for t in gens:
            nr = (r + t) % m
            if d + t < dist[nr]:
                dist[nr] = d + t
                heapq.heappush(heap, (d + t, nr))
    gaps = []
    for r in range(m):
        v = r
        while v < dist[r]:
            gaps.append(v)
            v += m
    gaps.sort()
    return gaps, (gaps[-1] if gaps else -1)


def min_detour_height(transitions, x, y, cap):
    """Smallest B' >= max(x, y) (and <= cap) with y reachable from x in
    [0, B'], or None if no B' <= cap works.  Reachability is monotone
    in B', so this is well defined; binary search.
    """
    start = max(x, y)
    T = tuple(sorted(set(transitions)))

    def ok(Bp):
        # Transitions larger than Bp simply never fire inside [0, Bp].
        seen = 1 << x
        frontier = seen
        while frontier:
            frontier = step_mask(Bp, T, frontier) & ~seen
            seen |= frontier
        return (seen >> y) & 1 == 1

    if not ok(cap):
        return None
    lo, hi = start, cap
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def reachable_2vas_box(B, transitions2d, start):
    """Reachable set in the box [0, B]^2 under 2D vector transitions."""
    seen = {start}
    queue = deque([start])
    while queue:
        a, b = queue.popleft()
        for da, db in transitions2d:
            w = (a + da, b + db)
            if 0 <= w[0] <= B and 0 <= w[1] <= B and w not in seen:
                seen.add(w)
                queue.append(w)
    return seen


def density(B, transitions):
    """Fraction of ordered pairs (x, y) with y reachable from x."""
    rows = reachability_matrix(B, transitions)
    pairs = sum(bin(row).count("1") for row in rows)
    return Fraction(pairs, (B + 1) ** 2)
