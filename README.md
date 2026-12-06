# Zarankiewicz's problem for n X (n+1) matrices

Carlo Corti, [OEIS A006618](https://oeis.org/A006618). Package v1.0.1. [GitHub repository](https://github.com/carcorti/A006618) · [Zenodo concept DOI](https://doi.org/10.5281/zenodo.24897908)

The term `a(n)` is the least number of ones that forces an all-one `2 X 4` submatrix in an `n X (n+1)` binary matrix. Write `z(r,c;2,4)` for the maximum weight of an avoiding `r X c` matrix. Then `a(n) = z(n,n+1;2,4) + 1`.

The extension covers `a(11..15) = 68, 77, 87, 99, 107`. The first four terms come from the maxima 67, 76, 86 and 98 in Kay's Table A.3 (page 37). The horizontal coordinate counts matrix rows. Applying the same conversion to the cells for `n = 4..10` reproduces the OEIS prefix over those indices. [Kay's Table A.3](https://andrewkay.name/maths/Efficient_algorithms_for_the_Zarankiewicz_problem.pdf#page=37) · [OEIS revision 17](https://oeis.org/A006618/internal)

For `n = 15`, delete one row from a putative avoiding matrix of weight `W`. Each of the 15 deletions leaves at most 99 ones by the A006619 result `z(14,16;2,4) = 99`. Summing the deletion inequalities gives `14 W <= 15 * 99`, hence `W <= 106`. The point–hyperplane incidence matrix of `PG(3,2)` with one singleton column appended attains 106. The inherited A006619 result uses Kay's auxiliary bound `z(13,16;2,4) <= 93`. Its proof and certificate reproduction instructions are in the exact versioned deposit. [A006619, v1.0.1, Section 6](https://doi.org/10.5281/zenodo.24891975)

## Files and verification

| File | Role |
|---|---|
| `paper/A006618.tex` | Monolithic note with the proof, explicit witness and bibliography. |
| `paper/A006618.pdf` | Compiled copy of the note. |
| `data/inputs.tsv` | Factual source extract with columns `source`, `rows`, `columns`, `quantity`, `value`. `threshold` is an OEIS value and `maximum` counts ones in an avoiding matrix. `OEIS-A006618` denotes revision 17, `Kay-A.3` denotes Table A.3, and `A006619-v1.0.1` denotes the versioned deposit cited above. |
| `data/b006618.txt` | Consecutive `n a(n)` pairs for `n = 3..15`. |
| `data/a006618.txt` | Documentary witness at `n = 15`. The header gives the index, threshold and matrix weight, followed by 15 rows of 16 bits each. |
| `check.py` | Reproduction and validation driver, written for this package from the proof construction. |
| `SHA256.txt` | SHA-256 manifest for every payload file except the manifest itself. |

Run the following from the package root with Python 3.10 or later. The check was run with Python 3.12.3 and uses the standard library.

```sh
python3 -B check.py
```

The check verifies the inventory and hashes, reproduces the complete b-file and witness bytes in memory, checks all 105 row pairs, evaluates the deletion bound from the cited input and compares the values and matrix with the note. The expected summary is `PASS: 13 terms, a(11..15) = 68, 77, 87, 99, 107; 106 ones; 105 row pairs`. It takes the source maxima as exact inputs. The upstream proof of 99 can be checked separately with the commands in the A006619 deposit.

The tabulated input values were transcribed from the cited sources and reconciled with the local OEIS snapshot and exact parent deposit. The consulted Kay PDF has SHA-256 `dda4d4397f9f47e189b2a2693da439c4083bcd0edb2d099fc1ca8b3a181e12ae`.

To build the note with a standard TeX Live installation, use a temporary output directory.

```sh
build_dir=$(mktemp -d)
pdflatex -halt-on-error -interaction=nonstopmode -output-directory="$build_dir" paper/A006618.tex
pdflatex -halt-on-error -interaction=nonstopmode -output-directory="$build_dir" paper/A006618.tex
```

The compiled note is `A006618.pdf` in that directory. Consult `CITATION.cff` for citation metadata and `LICENSE` for the MIT license. The [Zenodo concept DOI](https://doi.org/10.5281/zenodo.24897908) identifies the release series.
