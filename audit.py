"""Independent symbolic replay. Requires SymPy. No imports from build.py."""
from hashlib import sha256
from pathlib import Path
import json
import re
import sympy as sp

root = Path(__file__).resolve().parent
x = (sp.S.One,) + sp.symbols("x1:139")


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read_terms(name, digest):
    raw = (root / name).read_bytes()
    check(sha256(raw).hexdigest() == digest, f"hash of {name}")
    text = raw.decode("ascii").strip()
    terms = re.findall(r"[+-]?[^+-]+", text)
    check("".join(terms) == text, "term separators")
    poly = {}
    for term in terms:
        n = -1 if term.startswith("-") else 1
        literal = sp.S.One
        for factor in term.lstrip("+-").split("*"):
            if factor.isdecimal():
                n *= int(factor)
            else:
                match = re.fullmatch(r"x([1-9]\d*)(?:\^([1-4]))?", factor)
                check(match is not None, "malformed variable")
                literal *= x[int(match[1])] ** int(match[2] or 1)
        check(n and literal not in poly, "zero coefficient or duplicate monomial")
        poly[literal] = n
    return poly


def check_expansion(label, fs, weights, expected, size, maximum):
    expr = sp.Add(*(weights.get(str(i), 1)*f**2 for i, f in enumerate(fs))).expand()
    terms = expr.as_coefficients_dict()
    check(dict(terms) == expected, label + " coefficient comparison")
    check(len(terms) == size and max(abs(c) for c in terms.values()) == maximum, "score")
    check(expr.free_symbols == set(x[1:]), "support")
    check(max(sum(m.as_powers_dict().get(v, 0) for v in m.free_symbols)
              for m in terms) == 4, "degree")
    check(sp.igcd(*terms.values()) == 1, "content")
    print(f"{label} matches all {size} coefficients, degree 4, 138 variables, content 1")


def normalize(f):
    content, prim = sp.expand(f).as_content_primitive()
    check(content.is_Rational and content > 0 and prim != 0, "row normalization")
    return prim


def main():
    raw = (root / "source.json").read_bytes()
    check(sha256(raw).hexdigest() == "d15f0fd58a8e4af8776bdf6ab0e2565030743a917f496b606eec754cb1ec01e0",
          "source digest")
    source = json.loads(raw)["residuals"]
    fs = [sum(sp.Integer(t["coefficient"])*sp.prod(x[k] for k in t["monomial"])
              for t in row["terms"]) for row in source]
    previous = read_terms("upstream.txt", "5d40dcce7a72c1dda0be5d1fe35f198c2b4659e3cc668a6451a8d7b409a2134a")
    check_expansion("upstream", fs, {}, previous, 2252,
                    984933656955366154172834193616268128134132559224031213227897022261829343949957732650362197028547)
    scales, ops, weights = json.loads((root / "certificate.json").read_text())
    check(all(0 <= int(k) < 116 and type(w) is int and w > 0 for k, w in weights.items()), "weights")
    subs = {x[int(i)]: x[int(i)]*sp.Rational(*q) for i, q in scales.items()}
    check(all(key in x[2:] and val != 0 and val.is_finite is not False for key, val in subs.items()),
          "scales")
    fs = [normalize(f.xreplace(subs)) for f in fs]
    for kind, i, j, a, b in ops:
        check(i != j and b > 0, "singular operation")
        if kind == "add":
            check(0 <= i < 116 and 0 <= j < 116, "row index")
            fs[i] = normalize(fs[i] + sp.Rational(a, b)*fs[j])
        else:
            check(kind == "shear" and 2 <= i <= 138 and 0 <= j <= 138, "shear")
            change = {x[i]: x[i] + sp.Rational(a, b)*x[j]}
            fs = [normalize(f.xreplace(change)) if x[i] in f.free_symbols else f for f in fs]
    result = read_terms("quartic.txt", "e8909c04f3988821700f2eaef30b3ac9fc0e8b60e71a0ec7dfce563b8332b6b3")
    check_expansion("result", fs, weights, result, 2059,
                    23748382675772019819178970870541620997947241203072617438873572697472747402144095879948735356928)


if __name__ == "__main__":
    main()
