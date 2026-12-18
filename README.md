# Stock Chart Analysis in Practice

Reader resources for the book by Ming Che Lee, Ph.D.

## Start with the workbook and the first two charts

1. [Download the Excel workbook](Stock_Chart_Indicator_Calculator.xlsx) and open the **Start** tab.
2. In **Case A** and **Case B**, stop at session 67. Use each chart's own prior high and its own previous 20-session average volume. Write a sentence about each close before looking at the later rows.
3. Download the input files for [Chart A](opening_case_a.csv) and [Chart B](opening_case_b.csv) to reproduce the comparison. The workbook's **Reading Log** shows completed notes after you have worked through the question.

All price and volume histories are fictional. Dates label teaching inputs. The workbook and data reproduce the cases in the book.

## Download the complete companion

[Open the reader companion ZIP](Stock_Chart_Analysis_in_Practice_Reader_Companion.zip) and use the file's download button. Extract the ZIP, then open `START_HERE.md`. The ZIP includes the workbook, case data, a practice dataset, the indicator calculator, and the figure source directory with the code and data for rebuilding the illustrations.

## Run the Python calculator

Save the [calculator](indicator_calculator.py) and the two opening-case CSV files in the same folder. Python 3.10 or later is sufficient for the calculator. Run:

```bash
python indicator_calculator.py opening_case_a.csv -o a_calculated.csv
python indicator_calculator.py opening_case_b.csv -o b_calculated.csv
```

See the [calculator guide](CALCULATOR_README.md) for column definitions and warm-up conventions. It also explains how to read the results at session 67. The full ZIP includes steps for redrawing the illustrations and an optional prompt for checking a chart note.

These materials are for education. They illustrate how to check indicator calculations and chart observations.
