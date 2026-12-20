"""Dogruluk testleri: kaba kuvvetle karsilastirma ve ispat denetimi."""
import io
import itertools
import random

from drup_check import check
from gen import parity_chain, pigeonhole, random3
from zddsat import ZDD, Solver, enc


def brute_sat(nv, cls):
    for bits in itertools.product([False, True], repeat=nv):
        if all(any(bits[abs(l) - 1] == (l > 0) for l in c) for c in cls):
            return True
    return False


def test_zdd_ops():
    z = ZDD()
    a, b, c = z.single([2, 4]), z.single([2]), z.single([4, 6])
    f = z.union(z.union(a, b), c)
    assert z.count(f) == 3
    assert sorted(z.sets(z.minimal(f))) == [(2,), (4, 6)]
    assert sorted(z.sets(z.join(b, c))) == [(2, 4, 6)]
    t = z.single([2, 3, 6])  # x1, -x1, x3 -> totoloji
    assert z.notaut(z.union(t, c)) == c


def test_random_against_bruteforce():
    rnd = random.Random(1)
    for trial in range(300):
        n = rnd.randint(3, 9)
        nv, cls = random3(n, rnd.randint(3, 6 * n), seed=trial)
        for order in ("mincost", "index"):
            buf = io.StringIO()
            s = Solver(nv, cls, buf)
            sat = s.solve(order)
            assert sat == brute_sat(nv, cls), (trial, order)
            if not sat:
                assert check(cls, (buf.getvalue() + "0\n").splitlines()), trial


def test_families_unsat_and_proofs_verify():
    for nv, cls in [pigeonhole(3), pigeonhole(4), parity_chain(6), parity_chain(8, seed=3)]:
        buf = io.StringIO()
        s = Solver(nv, cls, buf)
        assert s.solve() is False
        assert check(cls, (buf.getvalue() + "0\n").splitlines())


if __name__ == "__main__":
    test_zdd_ops(); test_random_against_bruteforce(); test_families_unsat_and_proofs_verify()
    print("tum testler gecti")
