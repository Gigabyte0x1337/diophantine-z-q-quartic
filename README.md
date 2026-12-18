# A 2,059-term quartic in 138 variables for the integers over the rationals

[Expanded polynomial](quartic.txt) · [Certificate](certificate.json) · [Replay](build.py) · [Independent symbolic check](audit.py)

For every rational input `x1`, the polynomial in this repository has a rational witness exactly when the [balanced 138-variable polynomial of the ℤℚ Diophantine Project](https://github.com/JoseBrox/diophantine-z-q_improvements/tree/f4705766b5ff5336440221dc1be428cc641a98fa/computation/three_label_specified138_balanced_20261207) does. In fact the two sets of witnesses correspond bijectively. This is an exact algebraic equivalence at the fixed upstream parameter **N = 8**.

Under the arithmetic premises of that construction, this gives a single explicit integer polynomial defining ℤ in ℚ. The input is `x1`, and `x2` through `x138` are existentially quantified over ℚ.

| Expanded polynomial | Degree | Variables including input | Nonzero terms | Bits in largest absolute coefficient |
|---|---:|---:|---:|---:|
| [Upstream](upstream.txt) | 4 | 138 | 2,252 | 319 |
| [This version](quartic.txt) | 4 | 138 | 2,059 | 314 |

Both polynomials have integer content 1. The change removes 193 terms (8.57%) while keeping all 138 coordinates. The largest absolute coefficient in this version occurs at `x7*x8*x10^2` and is

```text
23748382675772019819178970870541620997947241203072617438873572697472747402144095879948735356928
```

This improves both tie-breakers in the [Big O Speedrun problem](https://bigospeedrun.com/other/z-diophantine-in-q) relative to this particular source. No claim of optimality is intended.

## Why the reduction works

An equation that has to vanish can replace a repeated calculation wherever it occurs in another equation. For example, the last two upstream equations share many terms. Requiring the first and their difference to vanish says exactly what requiring both to vanish says. Taking the difference **before** squaring keeps the repeated terms out of the expanded square. The same move alone on the original system saves 53 terms.

Write the original as the sum of the squares of the 116 quadratic residuals in [source.json](source.json). The certificate is a three-element array containing a scale table, an ordered list of operations, and a weight table. Residual indices start at **0** in source file order. Variable numbers start at **1**. The special index 0 in a coordinate substitution denotes the constant 1.

1. For each scale entry `i: [a,b]`, substitute `(a/b) x_i` for `x_i` simultaneously in every residual. All ten factors are nonzero and the input is unchanged. The inverse uses their reciprocals.
2. Apply the 35 operations in order. An `["add",i,j,a,b]` replaces residual $F_i$ by $bF_i+aF_j$ for distinct indices and $b>0$. On $F_j=0$ this vanishes exactly when the old $F_i$ vanishes. A `["shear",i,j,a,b]` substitutes $x_i+(a/b)x_j$ for $x_i$ throughout the system. Here $i$ is a witness index and $j$ is different from $i$. Translation is included by setting $x_0=1$. The inverse subtracts the same quantity. After scaling or changing a residual, clear denominators by their positive least common multiple, then divide by the positive gcd of its integer coefficients. Each normalization multiplies an equation by a nonzero constant.
3. For the resulting residuals $G_i$, form $P=\sum_i w_i G_i^2$. Nine weights are specified, with all others equal to 1. Every weight is a positive integer. Over the rationals every summand is nonnegative, so $P=0$ exactly when all $G_i=0$.

Thus reading the substitutions backwards recovers a bijective change of witnesses for each fixed input. Row operations and normalization preserve the common zero set. There is no division by a variable and no new denominator guard. The original guard equations remain enforced by the equivalence. The substitutions are affine, so the degree is at most four. The surviving term $16x_1^4$ proves equality.

## Reproduce

Run these commands from a checkout. The first uses only the Python 3.10+ standard library and compares the entire serialized output. The second regenerates the same file. The optional third uses SymPy (tested with 1.13.3) to replay the operations independently and compare both expansions coefficient by coefficient.

```sh
python build.py
python build.py --write
python audit.py
```

All inputs are included. No search, network access or unknown cutoff is required. The search used exact term counts, rational coordinate changes and an optimization over powers of small primes to choose scales. Only the finite certificate enters the proof. The SHA-256 of `quartic.txt`, including its final LF, is `e8909c04f3988821700f2eaef30b3ac9fc0e8b60e71a0ec7dfce563b8332b6b3`.

## Scope and credit

The [specified construction](https://github.com/JoseBrox/diophantine-z-q_improvements/blob/f4705766b5ff5336440221dc1be428cc641a98fa/computation/three_label_specified138_balanced_20261207/README.md) incorporates Carbon's balancing and inherits the [arithmetic inputs of the 142-variable construction](https://github.com/JoseBrox/diophantine-z-q_improvements/blob/f4705766b5ff5336440221dc1be428cc641a98fa/computation/three_label_specified_20261206/README.md). See the [upstream arithmetic notes](https://github.com/JoseBrox/diophantine-z-q_improvements/blob/f4705766b5ff5336440221dc1be428cc641a98fa/docs/arithmetic_inputs.md). This reduction adds no abc, OM or WM assumption. The checks here establish algebra and counts. They do not independently verify the upstream number theory or constitute a Lean proof.

**Source.** ℤℚ Diophantine Project contributors. *ℤ is Diophantine in ℚ*. 2026. [Main project](https://github.com/elliotglazer/diophantine-z-q) and [José Brox's improvements repository](https://github.com/JoseBrox/diophantine-z-q_improvements). The files `source.json` and `upstream.txt` are byte-identical copies of [system.json](https://github.com/JoseBrox/diophantine-z-q_improvements/blob/f4705766b5ff5336440221dc1be428cc641a98fa/computation/three_label_specified138_balanced_20261207/system.json) and [expanded-specified.txt](https://github.com/JoseBrox/diophantine-z-q_improvements/blob/f4705766b5ff5336440221dc1be428cc641a98fa/computation/three_label_specified138_balanced_20261207/expanded-specified.txt) from commit `f4705766b5ff5336440221dc1be428cc641a98fa`, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Adaptation.** Gigabyte0x1337 with OpenAI Codex. The witness changes, row operations, weighting, new expansion and replay scripts are the contribution here. Distributed under [CC BY 4.0](LICENSE).
