"""Deney formul aileleri: guvercin yuvasi, parite zinciri, rastgele 3-SAT."""
import random


def pigeonhole(n):
    """n+1 guvercin, n yuva. Degisken p(i,j) = i*n + j + 1."""
    var = lambda i, j: i * n + j + 1
    cls = [[var(i, j) for j in range(n)] for i in range(n + 1)]
    for j in range(n):
        for i in range(n + 1):
            for k in range(i + 1, n + 1):
                cls.append([-var(i, j), -var(k, j)])
    return (n + 1) * n, cls


def xor_clauses(vs, parity):
    out = []
    k = len(vs)
    for m in range(1 << k):
        signs = [(m >> t) & 1 for t in range(k)]
        # m'deki 1'ler negatif literal; yasakli atama paritesi != parity
        if sum(signs) % 2 == (0 if parity else 1):
            out.append([-v if s else v for v, s in zip(vs, signs)])
    return out


def parity_chain(n, seed=0):
    """x1 ^ ... ^ xn = 0 ve = 1 iki farkli zincirle (UNSAT). Ara degiskenlerle 3-XOR."""
    rnd = random.Random(seed)
    xs = list(range(1, n + 1))
    nxt = n + 1
    cls = []

    def chain(order, parity):
        nonlocal nxt
        acc = order[0]
        for x in order[1:-1]:
            t = nxt; nxt += 1
            cls.extend(xor_clauses([acc, x, t], 0))   # acc ^ x ^ t = 0
            acc = t
        cls.extend(xor_clauses([acc, order[-1]], parity))

    chain(xs, 0)
    perm = xs[:]; rnd.shuffle(perm)
    chain(perm, 1)
    return nxt - 1, cls


def random3(n, m, seed=0):
    rnd = random.Random(seed)
    cls = []
    for _ in range(m):
        vs = rnd.sample(range(1, n + 1), 3)
        cls.append([v if rnd.random() < 0.5 else -v for v in vs])
    return n, cls


def dimacs(nv, cls):
    return f"p cnf {nv} {len(cls)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cls)
