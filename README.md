# Covering array, 132 rows, strength 6, 10 binary parameters

**Instance.** The MAKE model (CT Competition INDUSTRIAL_10) at strength 6: 10 binary parameters, strength t = 6,
with one constraint. Parameter 3 = 1 and parameter 2 = 1 may not both hold. Parameters
and values are numbered from 0.

**Result.** This file, `best.rows.json`, is a covering array of 132 rows. It is smaller
than the 137 reported in 2015 (Petke et al., IEEE Transactions on Software Engineering,
doi 10.1109/TSE.2015.2421279). No smaller figure for this instance was found; the best in the CT Competition 2023 results is 161.

**Contents.**

| File | What it is |
|---|---|
| `best.rows.json` | The 132 rows. Each row gives one value for each of the 10 parameters. |
| `run.ind10_t6.model` | The instance definition: strength, parameter count, domain sizes. |
| `run.ind10.cons` | The constraint, in CASA format. |
| `check_ca.py` | The checker. Standard library only. |
| `check_output.txt` | The checker's output for this package. |
| `SHA256SUMS` | SHA-256 hash of every other file in this folder. |

**How to check it.** From this folder, with Python 3 (no installs needed):

    python3 -I check_ca.py

It prints the row count, how many rows are distinct, how many rows break the constraint,
and how many valid 6-way combinations are not covered. A pass means: no rows break the
constraint, and every valid 6-way combination appears in some row. The expected output
is in `check_output.txt`:

    rows 132 distinct 132 violating_rows 0 valid_t_tuples 12320 uncovered 0

Verify the files with `shasum -a 256 -c SHA256SUMS`.

**Credit.** Adam Faust, MOBLUEHQ

**Licence.** The array and model files are CC BY 4.0; the checker is MIT (see `LICENSE`). Please cite this record or credit "Adam Faust, MOBLUEHQ".
