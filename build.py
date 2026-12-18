"""Replay a finite certificate on the pinned 116 quadratic equations. Python >= 3.10."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import gcd, lcm, prod
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
SOURCE_HASH = "d15f0fd58a8e4af8776bdf6ab0e2565030743a917f496b606eec754cb1ec01e0"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def primitive(row):
    """Clear denominators and divide by positive content, retaining the sign."""
    denominator = lcm(*(c.denominator for c in row.values()))
    integers = {k: int(c * denominator) for k, c in row.items() if c}
    content = gcd(*integers.values())
    require(content > 0, "zero residual")
    return {k: c // content for k, c in integers.items()}


def load_rows():
    raw = (ROOT / "source.json").read_bytes()
    require(sha256(raw).hexdigest() == SOURCE_HASH, "unexpected upstream system")
    data = json.loads(raw)
    require((data["variables"], data["input"], len(data["residuals"])) == (138, 1, 116),
            "unexpected dimensions")
    rows = []
    for r in data["residuals"]:
        row = {}
        for term in r["terms"]:
            m = tuple(sorted(term["monomial"]))
            require(len(m) <= 2 and m not in row and term["parameterPower"] == 0,
                    "expected an explicit quadratic")
            row[m] = int(term["coefficient"])
        rows.append(row)
    return rows


def substitute(row, substitutions):
    out = Counter()
    for monomial, coefficient in row.items():
        choices = [substitutions.get(i, [(i, 1)]) for i in monomial]
        for factors in product(*choices):
            key = tuple(sorted(i for i, _ in factors if i))
            out[key] += coefficient * prod(c for _, c in factors)
    return primitive(out)


def replay(rows, certificate):
    scales, operations, weights = certificate
    scales = {int(i): Fraction(a, b) for i, (a, b) in scales.items()}
    require(all(2 <= i <= 138 and q for i, q in scales.items()), "bad coordinate scale")
    table = {i: [(i, q)] for i, q in scales.items()}
    rows = [substitute(r, table) for r in rows]
    for kind, i, j, a, b in operations:
        require(isinstance(a, int) and isinstance(b, int) and b > 0 and i != j, "bad operation")
        if kind == "add":
            require(0 <= i < len(rows) and 0 <= j < len(rows), "bad residual index")
            f, g = rows[i], rows[j]
            rows[i] = primitive({m: b*f.get(m, 0) + a*g.get(m, 0) for m in f.keys() | g.keys()})
        elif kind == "shear":
            require(2 <= i <= 138 and 0 <= j <= 138, "bad witness index")
            table = {i: [(i, 1), (j, Fraction(a, b))]}
            rows = [substitute(r, table) for r in rows]
        else:
            raise ValueError("unknown operation")
    weights = {int(i): w for i, w in weights.items()}
    require(all(0 <= i < len(rows) and isinstance(w, int) and w > 0 for i, w in weights.items()),
            "expected positive integer weights")
    return rows, weights


def expand(rows, weights):
    poly = Counter()
    for i, row in enumerate(rows):
        for m, a in row.items():
            for n, b in row.items():
                poly[tuple(sorted(m+n))] += weights.get(i, 1)*a*b
    return {m: c for m, c in poly.items() if c}


def render(poly):
    parts = []
    for m, c in sorted(poly.items()):
        letters = [f"x{i}" if d == 1 else f"x{i}^{d}" for i, d in Counter(m).items()]
        coeff = [] if m and abs(c) == 1 else [str(abs(c))]
        parts.append(("-" if c < 0 else "+") + "*".join(coeff + letters))
    return ("".join(parts).lstrip("+") + "\n").encode("ascii")


def report(name, poly):
    variables = {i for m in poly for i in m}
    require(variables == set(range(1, 139)), "coordinate support changed")
    require(max(map(len, poly)) == 4 and gcd(*poly.values()) == 1, "wrong degree or content")
    height = max(map(abs, poly.values()))
    print(f"{name}   variables={len(variables)} degree=4 terms={len(poly)} bits={height.bit_length()}")
    print(f"maximum={height}")


def main():
    rows = load_rows()
    original = expand(rows, {})
    report("source", original)
    require(len(original) == 2252, "wrong source expansion")
    cert = json.loads((ROOT / "certificate.json").read_text())
    target = expand(*replay(rows, cert))
    report("result", target)
    data = render(target)
    path = ROOT / "quartic.txt"
    if sys.argv[1:] == ["--write"]:
        path.write_bytes(data)
    else:
        require(not sys.argv[1:], "usage: python build.py [--write]")
        require(path.read_bytes() == data, "published polynomial does not match replay")
    print(f"quartic.txt   sha256={sha256(data).hexdigest()}   bytes={len(data)}")


if __name__ == "__main__":
    main()
