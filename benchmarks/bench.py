"""Benchmark tables for boundedcounter-lab. Run: python3 -m benchmarks.bench"""

import random
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import gcd

from boundedcounter.core import (
    all_transition_subsets,
    count_sc_formula,
    density,
    diameter,
    min_detour_height,
    reachable_2vas_box,
    reachable_mask,
    reachable_set,
    reachable_unbounded,
    reachability_matrix,
    sc_criterion,
    sccs,
    semigroup_gaps,
    shortest_path,
    strongly_connected,
    transition_gcd,
)


def table1_sc_census():
    print("== 1. Strong-connectivity census over all transition subsets ==")
    for B in range(1, 9):
        sc = crit = naive = 0
        for T in all_transition_subsets(B):
            if strongly_connected(B, T):
                sc += 1
            if sc_criterion(B, T):
                crit += 1
            a = any(t > 0 for t in T)
            b = any(t < 0 for t in T)
            if a and b and transition_gcd(T) == 1:
                naive += 1
        print(f"B={B} subsets={2 ** (2 * B)} strongly_connected={sc} "
              f"criterion={crit} formula={count_sc_formula(B)} "
              f"criterion_false_positives={crit - sc} "
              f"naive_both_signs_gcd1={naive} naive_fp={naive - sc}")


def table2_scc_distribution():
    print("== 2. Number of SCCs, distribution over all subsets ==")
    for B in range(1, 8):
        dist = Counter(len(sccs(B, T)) for T in all_transition_subsets(B))
        print(f"B={B} {sorted(dist.items())}")


def table3_gcd_class():
    print("== 3. Reachable set vs gcd class {y: y = x mod g} ==")
    for B in range(1, 9):
        bad = tot = 0
        for T in all_transition_subsets(B):
            if not T:
                continue
            g = transition_gcd(T)
            for x in range(B + 1):
                tot += 1
                want = sum(1 << y for y in range(B + 1) if (y - x) % g == 0)
                if reachable_mask(B, T, x) != want:
                    bad += 1
        print(f"B={B} not_full_gcd_class={bad}/{tot}")


def table4_diameter():
    print("== 4. Diameter distribution over all subsets ==")
    for B in range(1, 8):
        dist = Counter(diameter(B, T) for T in all_transition_subsets(B))
        print(f"B={B} {sorted(dist.items())}")
    print("-- max diameter among strongly connected pairs {a, -b}, a,b >= 2 --")
    for B in (20, 30, 50, 100):
        best = (0, None)
        for a in range(2, B + 1):
            for b in range(2, B + 1):
                if gcd(a, b) != 1:
                    continue
                T = (a, -b)
                if strongly_connected(B, T):
                    d = diameter(B, T)
                    if d > best[0]:
                        best = (d, (a, b))
        print(f"B={B} max_diameter={best[0]} at (a,b)={best[1]}")


def table5_detour():
    print("== 5. Minimal detour height, |T| <= 3 in [-5,5], x,y in [0,5] ==")
    dist = Counter()
    never = tot = 0
    best = (0, None)
    for r in range(4):
        for T in combinations([t for t in range(-5, 6) if t], r):
            for x in range(6):
                for y in range(6):
                    tot += 1
                    h = min_detour_height(T, x, y, 40)
                    if h is None:
                        never += 1
                    else:
                        e = h - max(x, y)
                        dist[e] += 1
                        if e > best[0]:
                            best = (e, (T, x, y, h, shortest_path(h, T, x, y)))
    print(f"total={tot} no_height<=40={never} excess={sorted(dist.items())}")
    print(f"max excess={best[0]} example T,x,y,height,path={best[1]}")


def table6_ablations():
    print("== 6. Ablations ==")
    for B in range(1, 9):
        sc = sum(
            1 for T in all_transition_subsets(B)
            if strongly_connected(B, tuple(sorted(set(T) | {-t for t in T})))
        )
        print(f"symmetric closure strongly connected B={B}: {sc}/{2 ** (2 * B)}")
    for B in range(1, 8):
        dis = tot = 0
        for T in all_transition_subsets(B):
            rows = reachability_matrix(B, T)
            for x in range(B + 1):
                for y in range(B + 1):
                    tot += 1
                    if reachable_unbounded(T, x, y) and not (rows[x] >> y) & 1:
                        dis += 1
        print(f"unbounded yes / bounded no B={B}: {dis}/{tot}")
    # One-sided: reachable from 0 is the semigroup; gaps are Frobenius gaps.
    for gens in ([3, 5], [4, 6, 9], [6, 10, 15]):
        gaps, frob = semigroup_gaps(gens)
        print(f"semigroup {gens}: gaps={gaps} frobenius={frob}")


def table7_semigroup_pairs():
    print("== 7. Frobenius pairs: f(a,b) = ab-a-b, genus (a-1)(b-1)/2 ==")
    ok = tot = 0
    for a in range(2, 13):
        for b in range(a + 1, 13):
            if gcd(a, b) != 1:
                continue
            tot += 1
            gaps, frob = semigroup_gaps([a, b])
            if frob == a * b - a - b and len(gaps) == (a - 1) * (b - 1) // 2:
                ok += 1
    print(f"pairs checked={tot} matching={ok}")


def table8_two_vas():
    print("== 8. Two-counter box [0,B]^2 ==")
    for B in (3, 5, 10):
        reach = reachable_2vas_box(B, [(1, -1), (-1, 1)], (B // 2, B // 2))
        print(f"swap steps B={B} from center: reachable={len(reach)} "
              f"of {(B + 1) ** 2} (sum invariant)")
    for B in (3, 5, 10, 20):
        reach = reachable_2vas_box(B, [(2, -1), (-1, 2)], (0, 1))
        proj1 = {a for a, _ in reach}
        proj2 = {b for _, b in reach}
        print(f"(2,-1)/(-1,2) B={B} from (0,1): reachable={len(reach)} "
              f"of {(B + 1) ** 2}, projections {len(proj1)}x{len(proj2)} "
              f"(coordinate sum grows by 1 each step)")
    for B in (5, 10):
        T = [(2, 0), (-1, 1), (0, -2), (1, 1), (-1, -1)]
        reach = reachable_2vas_box(B, T, (0, 0))
        print(f"mixed steps B={B} from (0,0): reachable={len(reach)} "
              f"of {(B + 1) ** 2}")


def table9_witness_bits():
    print("== 9. Shortest witness vs input bits (B = 2^k - 1) ==")
    for k in range(2, 11):
        B = 2 ** k - 1
        d1 = diameter(B, (1, -B))
        d2 = diameter(B, (2, -(B - 1))) if B > 2 else None
        print(f"k={k} B={B} diameter(+1,-B)={d1} diameter(+2,-(B-1))={d2}")


def table10_random():
    print("== 10. Random transition subsets (seeded) ==")
    rng = random.Random(20261225)
    for B, size in ((50, 3), (50, 6), (100, 3), (100, 6)):
        trials = 200
        sc = 0
        dens = Fraction(0)
        diams = []
        for _ in range(trials):
            vals = [t for t in range(-B, B + 1) if t]
            T = tuple(sorted(rng.sample(vals, size)))
            if strongly_connected(B, T):
                sc += 1
            dens += density(B, T)
            diams.append(diameter(B, T))
        print(f"B={B} |T|={size} trials={trials} strongly_connected={sc} "
              f"mean_density={float(dens / trials):.4f} "
              f"mean_diameter={sum(diams) / trials:.2f} "
              f"max_diameter={max(diams)}")


def main():
    start = time.time()
    for fn in (table1_sc_census, table2_scc_distribution, table3_gcd_class,
               table4_diameter, table5_detour, table6_ablations,
               table7_semigroup_pairs, table8_two_vas, table9_witness_bits,
               table10_random):
        fn()
    print(f"total {time.time() - start:.1f}s")


if __name__ == "__main__":
    main()
