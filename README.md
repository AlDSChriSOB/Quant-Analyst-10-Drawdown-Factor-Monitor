# A10 · Drawdown and factor coupling monitor

A portfolio risk analyst can separate drawdown concentration across two broad regional research benchmarks from a distinct return co-movement proxy. Nothing here measures crowded holdings. An alert is an investigation prompt, not a trade, stress forecast or claim of illiquidity.

## Measured result

420 aligned months, 1991–2025. **57** months had both market benchmarks at least 20% below their previous peaks. At February 2009, month-end drawdowns reached **−50.31% US** and **−55.94% developed ex-US**, the deepest observations in the selected window. **156** overlapping 36-month HML windows reached a fixed +0.65 correlation review threshold; at December 2025, correlation was **+0.60**, below that threshold.

## Implementation, use and limitations

Use Python 3.10+, `python run.py` then `python -m unittest -v`. For the original inputs, give `--cache` a folder containing `us.zip` and `ex.zip`. Open `index.html` locally, use `quarterly.csv` for derived quarter-end marks, and consult `report.json` for source hashes and contiguous historical episodes. Raw benchmark and factor returns are not included.

- Reconstruct USD market benchmark total returns as Mkt−RF plus each file's RF, compound, and compare valuations to a running peak beginning at 1. The study does not show losses before the start date or within a month.
- Pearson correlations use the current realised observation and previous 35 months: HML US vs ex-US, US SMB vs HML, and US vs ex-US market returns. A high positive HML correlation suggests common behaviour only. The threshold is a demonstration review rule, not statistically calibrated.
- Overlapping not-independent windows, snapshot revisions and publication lags restrict interpretation. Validate actual crowding with independently authorised positions, volume, liquidity and financing data rather than inferring positions from prices.

Source: [Kenneth R. French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), US and Developed ex-US 3 Factors. No endorsement or investment recommendation.
