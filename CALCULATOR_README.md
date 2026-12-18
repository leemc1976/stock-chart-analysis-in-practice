# Chart indicator calculator

The calculator uses the Python standard library. It needs no packages, login, network connection, or price service. Use Python 3.10 or newer. Start with `calculator_sample.csv`, which contains 48 fictional daily bars.

```sh
python indicator_calculator.py calculator_sample.csv -o calculated.csv
```

On Windows, use `py` instead of `python` if that is your Python launcher. Open `calculated.csv` in a spreadsheet or text editor. Without `-o`, the calculator prints the CSV to your terminal.

## Read the output

The first six columns repeat the input. The added columns provide SMA20, EMA12, EMA26, RSI14, MACD, its nine-value signal and histogram, true range, ATR14, the previous 20 sessions' average volume, and current relative volume. Empty entries indicate insufficient data or an unavailable ratio. When the previous volume average is zero, relative volume is unavailable. The script keeps the main calculations at full floating-point precision and displays up to eight decimal places.

The EMA starts with its first full-window mean. Wilder smoothing starts with the mean of 14 changes for RSI and 14 true ranges for ATR. A wholly flat initialized RSI is set to 50 in this calculator. The first true range uses high minus low. The relative-volume denominator excludes the current session. Different platforms can use other warm-up histories, session filters, and rounding. Check inputs and settings before comparing values.

## Verify Chapter 1

```sh
python indicator_calculator.py opening_case_a.csv -o case_a_calculated.csv
python indicator_calculator.py opening_case_b.csv -o case_b_calculated.csv
```

The two inputs reproduce the original fictional chart series. The assigned calendar dates are synthetic identifiers for session order. The 67th data row is the decision session in each file. In both resulting rows the close is $105 and RSI rounds to 72. The previous 20-session volume average is 1,000,000 shares in both files. Current volume divided by that average gives 1.8 for A and 0.8 for B. Compare the highs of the previous 20 data rows to recover the two range ceilings. Rows after the decision show the reveal.

## Use your own data

Supply a comma-separated file with `date,open,high,low,close,volume` headers. Use ISO dates in `YYYY-MM-DD` form, one bar per day, in increasing order. Choose one consistent price basis and session convention. Use plain numeric prices without currency symbols or thousands separators and nonnegative whole-number volume. The calculator reads the file and writes its results to a different file.

The calculations describe the supplied bars. The included chart data and examples are for education and use no real securities.
