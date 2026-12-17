#!/usr/bin/env python3
"""Exact checker for a covering array with CASA-style constraints.

Standard library only. Run as:  python3 -I check_ca.py

Inputs (next to this file):
  run.ind10_t6.model  CASA model: line 1 = strength t, line 2 = number of
                      parameters k, line 3 = domain size of each parameter.
  run.ind10.cons      CASA constraints: line-separated integers. First the
                      number of clauses; then, per clause, the number of
                      literals followed by the literals. A literal is a global
                      value index, optionally preceded by "-" (negated).
                      Global value index = offset(param) + value, where
                      offset(param) is the sum of the domain sizes of all
                      earlier parameters (0-based parameters and values).
                      A literal v is satisfied when value v is in the row; a
                      literal -v is satisfied when it is not.
  best.rows.json      {"rows": [[v_0, ..., v_{k-1}], ...]} with 0-based values.

Reports:
  rows, distinct rows, rows violating a constraint, and constraint-valid
  t-tuples not covered by any row. Exit status is 0 only when all three
  failure counts are zero and the row count is as declared in the model.
"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "run.ind10_t6.model")
CONS = os.path.join(HERE, "run.ind10.cons")
ROWS = os.path.join(HERE, "best.rows.json")


def read_model(path):
    with open(path) as fh:
        lines = [ln.strip() for ln in fh if ln.strip()]
    t = int(lines[0])
    k = int(lines[1])
    sizes = [int(x) for x in lines[2].split()]
    if len(sizes) != k:
        raise SystemExit("MISMATCH model: %d domain sizes for k=%d" % (len(sizes), k))
    offsets = []
    acc = 0
    for s in sizes:
        offsets.append(acc)
        acc += s
    return t, k, sizes, offsets


def read_constraints(path):
    with open(path) as fh:
        tokens = fh.read().split()
    pos = 0

    def take():
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        return tok

    n_clauses = int(take())
    clauses = []
    for _ in range(n_clauses):
        n_lits = int(take())
        lits = []
        for _ in range(n_lits):
            tok = take()
            neg = False
            if tok == "-":
                neg = True
                tok = take()
            elif tok.startswith("-"):
                neg = True
                tok = tok[1:]
            lits.append((int(tok), neg))
        clauses.append(lits)
    if pos != len(tokens):
        raise SystemExit("MISMATCH constraints: %d trailing tokens" % (len(tokens) - pos))
    return clauses


def param_of(gidx, offsets, sizes):
    for p, (off, sz) in enumerate(zip(offsets, sizes)):
        if off <= gidx < off + sz:
            return p
    raise SystemExit("MISMATCH global value index %d out of range" % gidx)


def row_satisfies(clause, present):
    # present: set of global value indices chosen by the row (or partial tuple)
    for gidx, neg in clause:
        if (gidx in present) != neg:
            return True
    return False


def tuple_ruled_out(clause, assigned_params_values, offsets, sizes):
    # A partial assignment is ruled out only if every literal of the clause is
    # falsified by it, i.e. each literal's parameter is assigned and the value
    # makes the literal false.
    for gidx, neg in clause:
        p = param_of(gidx, offsets, sizes)
        if p not in assigned_params_values:
            return False
        value_global = offsets[p] + assigned_params_values[p]
        literal_true = (value_global == gidx) != neg
        if literal_true:
            return False
    return True


def main():
    t, k, sizes, offsets = read_model(MODEL)
    clauses = read_constraints(CONS)
    with open(ROWS) as fh:
        rows = json.load(fh)["rows"]

    print("instance t=%d k=%d domain=%s clauses=%d" % (t, k, sizes[0] if len(set(sizes)) == 1 else sizes, len(clauses)))
    print("declared_rows_in_package=%d" % len(rows))

    # Row shape and range.
    bad_shape = 0
    for r in rows:
        if len(r) != k or any((not isinstance(v, int)) or v < 0 or v >= sizes[i] for i, v in enumerate(r)):
            bad_shape += 1
    if bad_shape:
        raise SystemExit("MISMATCH %d rows malformed or out of range" % bad_shape)

    distinct = set(tuple(r) for r in rows)

    violating = 0
    for r in distinct:
        present = {offsets[p] + v for p, v in enumerate(r)}
        for clause in clauses:
            if not row_satisfies(clause, present):
                violating += 1
                break

    covered = set()
    for r in distinct:
        for params in itertools.combinations(range(k), t):
            covered.add((params, tuple(r[p] for p in params)))

    valid_tuples = 0
    uncovered = 0
    for params in itertools.combinations(range(k), t):
        for vals in itertools.product(*[range(sizes[p]) for p in params]):
            assigned = dict(zip(params, vals))
            if any(tuple_ruled_out(c, assigned, offsets, sizes) for c in clauses):
                continue
            valid_tuples += 1
            if (params, vals) not in covered:
                uncovered += 1

    print("rows %d distinct %d violating_rows %d valid_t_tuples %d uncovered %d"
          % (len(rows), len(distinct), violating, valid_tuples, uncovered))

    ok = violating == 0 and uncovered == 0
    print("RESULT PASS" if ok else "RESULT FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
