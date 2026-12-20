"""Basit ileri yonlu DRUP denetleyicisi (kucuk ornekler icin).

Her eklenen klauz C, mevcut formul + not(C) uzerinde birim yayilimla
celiski uretmeli (RUP). 'd' satirlari klauzu siler. Bos klauz ('0')
dogrulanirsa ispat gecerlidir.
"""
import sys
from collections import Counter


def unit_propagate_conflict(clauses, assumptions) -> bool:
    assign = {}
    for l in assumptions:
        if assign.get(abs(l), l > 0) != (l > 0):
            return True
        assign[abs(l)] = l > 0
    changed = True
    while changed:
        changed = False
        for c in clauses:
            unassigned, sat = None, False
            n_un = 0
            for l in c:
                v = assign.get(abs(l))
                if v is None:
                    n_un += 1; unassigned = l
                elif v == (l > 0):
                    sat = True; break
            if sat:
                continue
            if n_un == 0:
                return True
            if n_un == 1:
                assign[abs(unassigned)] = unassigned > 0
                changed = True
    return False


def check(cnf_clauses, proof_lines) -> bool:
    db = Counter(tuple(sorted(c)) for c in cnf_clauses)
    for line in proof_lines:
        toks = line.split()
        if not toks:
            continue
        delete = toks[0] == "d"
        lits = [int(t) for t in (toks[1:] if delete else toks)][:-1]
        key = tuple(sorted(lits))
        if delete:
            if db[key] > 0:
                db[key] -= 1
            continue
        active = [c for c, k in db.items() for _ in range(k)]
        if not unit_propagate_conflict(active, [-l for l in lits]):
            print(f"RUP basarisiz: {lits}", file=sys.stderr)
            return False
        if not lits:
            return True
        db[key] += 1
    return False


if __name__ == "__main__":
    from zddsat import parse_dimacs
    _, cls = parse_dimacs(open(sys.argv[1]).read())
    ok = check(cls, open(sys.argv[2]).read().splitlines())
    print("s VERIFIED" if ok else "s NOT VERIFIED")
    sys.exit(0 if ok else 1)
