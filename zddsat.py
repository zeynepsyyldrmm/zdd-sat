"""ZDD tabanli Davis-Putnam (ZRes tarzi) SAT cozucu + DRAT ispat kaydi.

Klauz kumesi tek bir ZDD olarak tutulur. Literal kodlamasi: degisken v icin
+v -> 2v, -v -> 2v+1. ZDD sirasi literal koduna gore artandir.

Degisken eleme (x):
    F   = F0 u x*F1 u -x*F2
    F'  = nosub( F0 u notaut(F1 (x) F2) )
burada (x) klauz dagitimi (join), notaut totoloji silme, nosub kapsanan
klauz silmedir. Tum islemler ZDD uzerinde yapilir.

Ispat: her yeni rezolvent DRAT'a RUP satiri olarak, silinen klauzlar 'd'
satiri olarak yazilir. Bu temel (baseline) yontemdir: ispat boyutu acik klauz
sayisiyla buyur, ZDD sikistirmasini kullanmaz. Amac acigi olculebilir kilmak.
"""
from __future__ import annotations

import sys
from typing import Iterator

sys.setrecursionlimit(100000)

EMPTY = 0   # bos aile  {}
BASE = 1    # bos kumeyi iceren aile {{}}


class ZDD:
    def __init__(self) -> None:
        self.nodes: list[tuple[int, int, int]] = [(1 << 60, 0, 0), (1 << 60, 1, 1)]
        self.unique: dict[tuple[int, int, int], int] = {}
        self.cache: dict[tuple, int] = {}

    # ---- temel ----
    def mk(self, v: int, lo: int, hi: int) -> int:
        if hi == EMPTY:
            return lo
        key = (v, lo, hi)
        n = self.unique.get(key)
        if n is None:
            n = len(self.nodes)
            self.nodes.append(key)
            self.unique[key] = n
        return n

    def top(self, f: int) -> int:
        return self.nodes[f][0]

    def lo(self, f: int) -> int:
        return self.nodes[f][1]

    def hi(self, f: int) -> int:
        return self.nodes[f][2]

    def single(self, clause: list[int]) -> int:
        f = BASE
        for lit in sorted(set(clause), reverse=True):
            f = self.mk(lit, EMPTY, f)
        return f

    # ---- kume islemleri ----
    def union(self, f: int, g: int) -> int:
        if f == EMPTY: return g
        if g == EMPTY or f == g: return f
        if f > g: f, g = g, f
        k = ("u", f, g)
        r = self.cache.get(k)
        if r is not None: return r
        tf, tg = self.top(f), self.top(g)
        if tf < tg:
            r = self.mk(tf, self.union(self.lo(f), g), self.hi(f))
        elif tg < tf:
            r = self.mk(tg, self.union(f, self.lo(g)), self.hi(g))
        else:
            r = self.mk(tf, self.union(self.lo(f), self.lo(g)), self.union(self.hi(f), self.hi(g)))
        self.cache[k] = r
        return r

    def diff(self, f: int, g: int) -> int:
        if f == EMPTY or f == g: return EMPTY
        if g == EMPTY: return f
        k = ("d", f, g)
        r = self.cache.get(k)
        if r is not None: return r
        tf, tg = self.top(f), self.top(g)
        if tf < tg:
            r = self.mk(tf, self.diff(self.lo(f), g), self.hi(f))
        elif tg < tf:
            r = self.diff(f, self.lo(g))
        else:
            r = self.mk(tf, self.diff(self.lo(f), self.lo(g)), self.diff(self.hi(f), self.hi(g)))
        self.cache[k] = r
        return r

    def onset(self, f: int, lit: int) -> int:
        """lit iceren kumeler, lit cikarilmis."""
        if f <= 1 or self.top(f) > lit: return EMPTY
        k = ("on", f, lit)
        r = self.cache.get(k)
        if r is not None: return r
        t = self.top(f)
        r = self.hi(f) if t == lit else self.mk(t, self.onset(self.lo(f), lit), self.onset(self.hi(f), lit))
        self.cache[k] = r
        return r

    def offset(self, f: int, lit: int) -> int:
        """lit icermeyen kumeler."""
        if f <= 1 or self.top(f) > lit: return f
        k = ("off", f, lit)
        r = self.cache.get(k)
        if r is not None: return r
        t = self.top(f)
        r = self.lo(f) if t == lit else self.mk(t, self.offset(self.lo(f), lit), self.offset(self.hi(f), lit))
        self.cache[k] = r
        return r

    def join(self, f: int, g: int) -> int:
        """{a u b : a in f, b in g}  (klauz dagitimi)."""
        if f == EMPTY or g == EMPTY: return EMPTY
        if f == BASE: return g
        if g == BASE: return f
        if f > g: f, g = g, f
        k = ("j", f, g)
        r = self.cache.get(k)
        if r is not None: return r
        tf, tg = self.top(f), self.top(g)
        if tf < tg:
            r = self.mk(tf, self.join(self.lo(f), g), self.join(self.hi(f), g))
        elif tg < tf:
            r = self.mk(tg, self.join(f, self.lo(g)), self.join(f, self.hi(g)))
        else:
            f0, f1, g0, g1 = self.lo(f), self.hi(f), self.lo(g), self.hi(g)
            hi = self.union(self.union(self.join(f1, g1), self.join(f1, g0)), self.join(f0, g1))
            r = self.mk(tf, self.join(f0, g0), hi)
        self.cache[k] = r
        return r

    def notaut(self, f: int) -> int:
        """Ayni degiskenin iki literalini iceren kumeleri sil."""
        if f <= 1: return f
        k = ("nt", f)
        r = self.cache.get(k)
        if r is not None: return r
        t = self.top(f)
        if t % 2 == 0:  # pozitif literal; hemen ardindan negatifi gelebilir
            hi = self.notaut(self.offset(self.hi(f), t + 1))
        else:
            hi = self.notaut(self.hi(f))
        r = self.mk(t, self.notaut(self.lo(f)), hi)
        self.cache[k] = r
        return r

    def nonsup(self, f: int, g: int) -> int:
        """f'teki, g'deki hicbir kumenin ust kumesi olmayan kumeler."""
        if g == EMPTY: return f
        if f == EMPTY or g == BASE or f == g: return EMPTY
        if f == BASE: return EMPTY if self.has_empty(g) else BASE
        k = ("ns", f, g)
        r = self.cache.get(k)
        if r is not None: return r
        tf, tg = self.top(f), self.top(g)
        if tg < tf:
            r = self.nonsup(f, self.lo(g))
        elif tf < tg:
            r = self.mk(tf, self.nonsup(self.lo(f), g), self.nonsup(self.hi(f), g))
        else:
            f0, f1, g0, g1 = self.lo(f), self.hi(f), self.lo(g), self.hi(g)
            r = self.mk(tf, self.nonsup(f0, g0), self.nonsup(self.nonsup(f1, g0), g1))
        self.cache[k] = r
        return r

    def minimal(self, f: int) -> int:
        """Kapsanan (ust kume) klauzlari sil."""
        if f <= 1: return f
        k = ("min", f)
        r = self.cache.get(k)
        if r is not None: return r
        lo = self.minimal(self.lo(f))
        hi = self.nonsup(self.minimal(self.hi(f)), lo)
        r = self.mk(self.top(f), lo, hi)
        self.cache[k] = r
        return r

    def has_empty(self, f: int) -> bool:
        while f > 1:
            f = self.lo(f)
        return f == BASE

    # ---- sayma / dolasma ----
    def count(self, f: int, memo: dict | None = None) -> int:
        if f <= 1: return f
        memo = {} if memo is None else memo
        r = memo.get(f)
        if r is None:
            r = self.count(self.lo(f), memo) + self.count(self.hi(f), memo)
            memo[f] = r
        return r

    def size(self, f: int) -> int:
        seen, st = set(), [f]
        while st:
            n = st.pop()
            if n <= 1 or n in seen: continue
            seen.add(n)
            st += [self.lo(n), self.hi(n)]
        return len(seen)

    def sets(self, f: int, prefix: tuple = ()) -> Iterator[tuple[int, ...]]:
        if f == EMPTY: return
        if f == BASE:
            yield prefix
            return
        yield from self.sets(self.lo(f), prefix)
        yield from self.sets(self.hi(f), prefix + (self.top(f),))


def enc(lit: int) -> int:
    return 2 * abs(lit) + (lit < 0)


def dec(code: int) -> int:
    return -(code // 2) if code & 1 else code // 2


class Solver:
    def __init__(self, nvars: int, clauses: list[list[int]], proof=None) -> None:
        self.z = ZDD()
        self.nvars = nvars
        self.proof = proof
        self.proof_lines = 0
        f = EMPTY
        for c in clauses:
            f = self.z.union(f, self.z.single([enc(l) for l in c]))
        self.f = self.z.minimal(self.z.notaut(f))
        self.peak_nodes = self.z.size(self.f)

    def _emit(self, fam: int, delete: bool) -> None:
        if self.proof is None: return
        for s in self.z.sets(fam):
            self.proof.write(("d " if delete else "") + " ".join(str(dec(c)) for c in s) + " 0\n")
            self.proof_lines += 1

    def _cost(self, v: int) -> int:
        z = self.z
        return z.count(z.onset(self.f, 2 * v)) * z.count(z.onset(self.f, 2 * v + 1))

    def eliminate(self, v: int) -> None:
        z = self.z
        p, n = 2 * v, 2 * v + 1
        f1, f2 = z.onset(self.f, p), z.onset(self.f, n)
        f0 = z.offset(z.offset(self.f, p), n)
        res = z.notaut(z.join(f1, f2))
        new_f = z.minimal(z.union(f0, res))
        added = z.diff(new_f, f0)                     # yeni rezolventler
        self._emit(added, delete=False)               # RUP: iki ebeveyn hala aktif
        removed = z.diff(self.f, new_f)               # x'li klauzlar + kapsananlar
        self._emit(removed, delete=True)
        self.f = new_f
        self.peak_nodes = max(self.peak_nodes, z.size(self.f))
        if len(z.cache) > 2_000_000:
            z.cache.clear()

    def solve(self, order: str = "mincost") -> bool:
        """True = SAT, False = UNSAT."""
        remaining = set(range(1, self.nvars + 1))
        while remaining:
            if self.z.has_empty(self.f):
                return False
            if self.f == EMPTY:
                return True
            if order == "mincost":
                v = min(remaining, key=self._cost)
            else:
                v = min(remaining)
            remaining.discard(v)
            self.eliminate(v)
        return not self.z.has_empty(self.f)


def parse_dimacs(text: str) -> tuple[int, list[list[int]]]:
    nvars, clauses, cur = 0, [], []
    for line in text.splitlines():
        line = line.strip()
        if not line or line[0] in "c%":
            continue
        if line[0] == "p":
            nvars = int(line.split()[2])
            continue
        for tok in line.split():
            x = int(tok)
            if x == 0:
                clauses.append(cur); cur = []
            else:
                cur.append(x); nvars = max(nvars, abs(x))
    return nvars, clauses


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="ZDD tabanli DP SAT cozucu")
    ap.add_argument("cnf")
    ap.add_argument("--proof", help="DRAT ispat dosyasi")
    ap.add_argument("--order", default="mincost", choices=["mincost", "index"])
    a = ap.parse_args()
    nv, cls = parse_dimacs(open(a.cnf).read())
    pf = open(a.proof, "w") if a.proof else None
    s = Solver(nv, cls, pf)
    sat = s.solve(a.order)
    if pf:
        if not sat:
            pf.write("0\n")
        pf.close()
    print("s SATISFIABLE" if sat else "s UNSATISFIABLE")
    print(f"c peak_zdd_nodes={s.peak_nodes} proof_lines={s.proof_lines}")
