# drawdown-calc

Compute the maximum drawdown of a price series from a CSV file —
the worst peak-to-trough decline, where it happened, how far the
series currently sits below its all-time peak, and the gain needed
to recover. Zero dependencies, Python 3.8+.

## Usage

```bash
python3 drawdown_calc.py prices.csv
python3 drawdown_calc.py prices.csv --price-col adj_close --date-col Date
cat prices.csv | python3 drawdown_calc.py
printf '100\n120\n90\n110\n' | python3 drawdown_calc.py
```

The CSV needs a price column (default `close`) and optionally a
date column (default `date`). Plain one-number-per-line input also
works.

## Example

```csv
date,close
2026-01-02,100
2026-02-02,120
2026-03-02,90
2026-04-02,110
```

```text
points:            4
max drawdown:      -25.00%
  peak:            2026-02-02  120
  trough:          2026-03-02  90
all-time peak:     2026-02-02  120
last:              2026-04-02  110
current drawdown:  -8.33%
gain to recover:   9.09%
```

## Tests

```bash
python3 -m unittest test_drawdown_calc.py
```
