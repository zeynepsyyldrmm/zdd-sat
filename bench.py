"""Olcum: ZDD tepe dugum sayisi vs acik DRAT ispat satiri."""
import io, sys, time
from gen import pigeonhole, parity_chain, random3
from zddsat import Solver
from drup_check import check

rows = []
cases = [(f"php-{n}", pigeonhole(n)) for n in range(3, 7)] + \
        [(f"parity-{n}", parity_chain(n, seed=n)) for n in (8, 12, 16, 20)] + \
        [(f"rand3-{n}", random3(n, int(5.5 * n), seed=n)) for n in (20, 30, 40)]
print("ornek,degisken,klauz,sonuc,sure_s,tepe_zdd_dugum,ispat_satiri,ispat/dugum,dogrulandi")
for name, (nv, cls) in cases:
    buf = io.StringIO(); t = time.time()
    s = Solver(nv, cls, buf); sat = s.solve(); dt = time.time() - t
    ver = "-"
    if not sat and s.proof_lines < 4000:
        ver = "evet" if check(cls, (buf.getvalue() + "0\n").splitlines()) else "HAYIR"
    print(f"{name},{nv},{len(cls)},{'SAT' if sat else 'UNSAT'},{dt:.2f},{s.peak_nodes},{s.proof_lines},{s.proof_lines/max(1,s.peak_nodes):.1f},{ver}", flush=True)
