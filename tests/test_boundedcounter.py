import unittest
from collections import Counter
from fractions import Fraction

from boundedcounter.core import (
    all_transition_subsets,
    count_sc_formula,
    density,
    diameter,
    distances,
    min_detour_height,
    min_steps,
    reachable_2vas_box,
    reachable_set,
    reachable_unbounded,
    sc_criterion,
    sccs,
    semigroup_gaps,
    shortest_path,
    strongly_connected,
    transition_gcd,
)


class TestReachability(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(reachable_set(3, (3, -2), 0), {0, 1, 3})
        self.assertEqual(reachable_set(3, (3, -2), 1), {1})  # vertex 1 is a sink
        self.assertEqual(reachable_set(3, (3, -2), 2), {0, 1, 2, 3})
        self.assertEqual(distances(3, (3, -2), 0), [0, 2, -1, 1])

    def test_shortest_path_valid_and_minimal(self):
        path = shortest_path(10, (3, -2), 0, 10)
        v = 0
        for t in path:
            v += t
            self.assertTrue(0 <= v <= 10)
        self.assertEqual(v, 10)
        self.assertEqual(len(path), distances(10, (3, -2), 0)[10])
        self.assertIsNone(shortest_path(3, (3, -2), 0, 2))
        self.assertEqual(shortest_path(3, (3, -2), 1, 1), [])

    def test_zero_transition_and_empty(self):
        self.assertEqual(reachable_set(2, (), 1), {1})
        self.assertEqual(reachable_set(2, (0,), 1), {1})
        self.assertFalse(strongly_connected(2, (0,)))
        self.assertTrue(strongly_connected(0, ()))

    def test_validation(self):
        with self.assertRaises(ValueError):
            reachable_set(2, (3,), 0)
        with self.assertRaises(ValueError):
            reachable_set(2, (1,), 3)


class TestStrongConnectivity(unittest.TestCase):
    def test_census_counts(self):
        expected_sc = {1: 1, 2: 8, 3: 41, 4: 204, 5: 880, 6: 3796, 7: 15649}
        expected_crit = {1: 1, 2: 8, 3: 43, 4: 204, 5: 903, 6: 3804, 7: 15760}
        for B in range(1, 8):
            sc = sum(1 for T in all_transition_subsets(B)
                     if strongly_connected(B, T))
            crit = sum(1 for T in all_transition_subsets(B)
                       if sc_criterion(B, T))
            self.assertEqual(sc, expected_sc[B], B)
            self.assertEqual(crit, expected_crit[B], B)
            self.assertEqual(count_sc_formula(B), crit, B)

    def test_criterion_necessary_not_sufficient(self):
        for B in range(1, 8):
            for T in all_transition_subsets(B):
                if strongly_connected(B, T):
                    self.assertTrue(sc_criterion(B, T), (B, T))
        # Smallest false positives: the upper bound traps parity.
        self.assertTrue(sc_criterion(3, (-2, 2, 3)))
        self.assertFalse(strongly_connected(3, (-2, 2, 3)))
        self.assertEqual(reachable_set(3, (-2, 2, 3), 0), {0, 1, 2, 3})
        self.assertEqual(sccs(3, (-2, 2, 3)),
                         [frozenset({0, 2}), frozenset({1, 3})])
        self.assertTrue(sc_criterion(3, (-3, -2, 2)))
        self.assertFalse(strongly_connected(3, (-3, -2, 2)))

    def test_both_signs_gcd1_not_enough(self):
        # a + b = 5 > B + 1 = 4: vertex 1 is a sink.
        self.assertEqual(transition_gcd((3, -2)), 1)
        self.assertEqual(min_steps((3, -2)), (3, 2))
        self.assertFalse(sc_criterion(3, (3, -2)))
        self.assertFalse(strongly_connected(3, (3, -2)))

    def test_sccs(self):
        comps = sccs(3, (3, -2))
        self.assertEqual(len(comps), 4)
        self.assertEqual(sccs(4, (2, -3)), [frozenset(range(5))])


class TestDiameterAndDensity(unittest.TestCase):
    def test_diameter(self):
        self.assertEqual(diameter(8, (1, -8)), 8)
        self.assertEqual(diameter(8, (-1,)), 8)
        self.assertEqual(diameter(5, (1, -1)), 5)

    def test_density(self):
        self.assertEqual(density(1, (1, -1)), Fraction(1))
        self.assertEqual(density(3, (3, -2)), Fraction(5, 8))


class TestAblations(unittest.TestCase):
    def test_unbounded_is_gcd(self):
        self.assertTrue(reachable_unbounded((6, -10), 0, 4))
        self.assertFalse(reachable_unbounded((6, -10), 0, 3))
        self.assertTrue(reachable_unbounded((), 2, 2))
        self.assertFalse(reachable_unbounded((), 2, 3))

    def test_semigroup_gaps(self):
        self.assertEqual(semigroup_gaps([3, 5]), ([1, 2, 4, 7], 7))
        self.assertEqual(semigroup_gaps([4, 6, 9]),
                         ([1, 2, 3, 5, 7, 11], 11))
        self.assertEqual(semigroup_gaps([1, 5]), ([], -1))
        with self.assertRaises(ValueError):
            semigroup_gaps([4, 6])

    def test_one_sided_reachable_is_semigroup_shift(self):
        # Positive-only transitions: reachable from x is x + semigroup.
        gaps, _ = semigroup_gaps([3, 5])
        reach = reachable_set(30, (3, 5), 0)
        self.assertEqual(reach, {v for v in range(31) if v not in gaps})

    def test_detour_height(self):
        # 0 -> 2 with steps +3/-2 needs headroom: 0,3,1,4,2 needs B' = 4.
        self.assertEqual(min_detour_height((3, -2), 0, 2, 20), 4)
        self.assertEqual(shortest_path(4, (3, -2), 0, 2), [3, -2, 3, -2])
        # Already reachable without detour.
        self.assertEqual(min_detour_height((3, -2), 0, 1, 20), 3)
        # gcd obstruction never resolves.
        self.assertIsNone(min_detour_height((2, -4), 0, 1, 30))
        # One-sided wrong direction never resolves.
        self.assertIsNone(min_detour_height((1,), 3, 0, 30))

    def test_symmetric_closure(self):
        T = (3, -2)
        S = tuple(sorted(set(T) | {-t for t in T}))
        self.assertFalse(strongly_connected(3, T))
        self.assertTrue(strongly_connected(3, S))


class TestTwoVasBox(unittest.TestCase):
    def test_invariant_sum(self):
        reach = reachable_2vas_box(5, [(1, -1), (-1, 1)], (2, 2))
        self.assertEqual(reach, {(a, 4 - a) for a in range(5)})

    def test_box_reachable_counts(self):
        reach = reachable_2vas_box(3, [(2, -1), (-1, 2)], (0, 0))
        self.assertIn((0, 0), reach)
        self.assertTrue(all(0 <= a <= 3 and 0 <= b <= 3 for a, b in reach))


class TestCensusDistributions(unittest.TestCase):
    def test_scc_count_distribution_small(self):
        dist = Counter(len(sccs(4, T)) for T in all_transition_subsets(4))
        self.assertEqual(dist, Counter({1: 204, 2: 5, 3: 11, 4: 3, 5: 33}))

    def test_gcd_class_not_always_full(self):
        bad = tot = 0
        for T in all_transition_subsets(4):
            if not T:
                continue
            g = transition_gcd(T)
            for x in range(5):
                tot += 1
                want = {y for y in range(5) if (y - x) % g == 0}
                if reachable_set(4, T, x) != want:
                    bad += 1
        self.assertEqual((bad, tot), (167, 1275))


if __name__ == "__main__":
    unittest.main()
