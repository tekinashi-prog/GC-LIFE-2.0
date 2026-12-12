# Trendlyzer

Trendlyzer is a lightweight Python toolkit for analyzing observations recorded at regular intervals, such as daily café sales or monthly airline passengers. Version 0.2.0 turns the original summarize-smooth-flag toolkit into a **time-series descriptive analytics** package. It profiles a series (central tendency, spread, shape), tests and measures its trend, finds seasonality and autocorrelation, checks stationarity, flags anomalies after removing trend and season, and runs an experiment comparing single smoothers against **combinations of smoothers**. Everything is printed as **tabular reports** (text grid, Markdown or CSV).

Requires Python 3.10 or later. All calculations are implemented from scratch with the standard library (`math`, `csv`, `functools`, `itertools`): no NumPy, pandas, SciPy, statsmodels or even `statistics` at runtime. Algorithms are written to be efficient (single-pass Welford variance, O(n) running-sum and prefix-sum moving averages, sort-once quantiles, cached parameter fits).

## Install and run

```sh
python -m pip install .
python -m unittest discover -s tests -v      # 78 tests
python demo.py                                # original cafe-sales demo
python demo_flights.py                        # full report on the seaborn flights data
python -m trendlyzer data/flights.csv --value passengers --labels year month --period 12
```

Command-line options: `--index COL` (numeric time column), `--period N` (detected from the ACF if omitted), `--holdout 12`, `--folds 3`, `--style grid|markdown`, `--out report.md`, `--csv-dir tables/` (one CSV per table).

`data/flights.csv` has the same columns as `seaborn.load_dataset("flights")` (year, month, passengers; 144 monthly rows). To rebuild it from seaborn: `sns.load_dataset("flights").to_csv("data/flights.csv", index=False)`. A complete sample report is in [`examples/flights_report.txt`](examples/flights_report.txt) (also `.md` and one CSV per table in `examples/tables/`).

## What the report contains

| Table | Method | How to read it |
| --- | --- | --- |
| Key findings | Plain-language summary of all results below | Start here. |
| Descriptive statistics | Mean, median, mode, trimmed / geometric / harmonic mean; SD, variance, range, IQR, MAD, CV; skewness, excess kurtosis; percentiles | Mean above median and positive skew mean a right tail. The mode is the exact most-frequent value, or the centre of the fullest Sturges histogram bin when nothing repeats. |
| Summary by cycle | Per-year (per-cycle) mean, median, SD, min, max, total, % change, compound growth | Shows level shift and growing volatility cycle by cycle. |
| Summary by season position | Per-month statistics and index vs overall mean (=100) | Shows the average seasonal shape. |
| Trend regression | OLS linear and log-linear fits with SE, t, p-value, R², 95% CI | Log-linear slope is a constant growth rate; the higher R² model fits better. |
| Mann-Kendall trend test | Non-parametric S, Z, p, Kendall tau-b, Sen slope; seasonal (Hirsch) version | Needs no normality; seasonal version cannot be fooled by seasonal swings. |
| Autocorrelation function / diagnostics | ACF, PACF, 95% band, Ljung-Box Q, ACF-based period detection | Slow ACF decay means trend; peaks at multiples of the period mean seasonality. |
| Decomposition summary / seasonal indices | Classical additive or multiplicative (auto-chosen), trend and seasonal strength (Hyndman) | Strength near 1 means that component dominates. |
| Stationarity (ADF) | Augmented Dickey-Fuller on level, 1st, seasonal and seasonal+1st differences, AIC lag choice | Statistic below the critical value rejects a unit root (stationary). |
| Residual anomalies | Robust modified z-score (MAD) on decomposition residuals | Ignores normal growth and peaks, unlike a raw z-score. |
| Smoother experiment | Rolling-origin back-test of 14 single and combined smoothers | See below. |
| Hold-out forecast / smoothed series | Actual vs forecast and observed vs smoothed for the best method | |

### Results on the flights data (all verified, see Testing)

- Mean 280.3, median 265.5, SD 120.0, skewness +0.58. Yearly means grow from 126.7 to 476.2 (12.8% compound growth per year); seasonal swings grow with the level, so the **multiplicative** model is selected automatically.
- Linear slope +2.66 passengers/month (R² 0.854); log-linear growth +1.01% per month (R² 0.902). Mann-Kendall and seasonal Mann-Kendall both say *increasing*.
- Period 12 is detected automatically. July and August run about 25% above average, November about 20% below. Trend strength 0.99, seasonal strength 0.93.
- ADF on the level is 0.815 (non-stationary); seasonal differencing reaches stationarity.
- Four points are flagged after removing trend and season (1951-Mar, 1952-Feb, 1953-Apr, 1960-Mar), each only just beyond the cutoff. The plain z-score flags none.

## The smoother experiment: single methods vs combinations

Smoothers (all in `smoothers.py`, all return a `TimeSeries`, most can also `forecast()`):

| Class | Idea |
| --- | --- |
| `MovingAverageSmoother`, `WeightedMovingAverageSmoother` | Trailing window average (running sums), optional weights. |
| `ExponentialSmoother` | Simple exponential smoothing; `.fit(series)` tunes alpha. |
| `DoubleExponentialSmoother` | Holt's linear trend (optionally damped); `.fit()` tunes alpha, beta. |
| `HoltWintersSmoother` | Level + trend + additive or multiplicative seasonality; `.fit()` tunes alpha, beta, gamma. |
| `SeasonalNaiveSmoother` | Benchmark: repeat last season. |
| `ChainedSmoother([a, b])` | **Combination:** output of one feeds the next (MA then exponential). |
| `BlendedSmoother([a, b], weights)` | **Combination:** weighted average of several smoothers. |
| `DeseasonalizedSmoother(base, period)` | **Combination:** remove seasonality, smooth, restore seasonality. |
| `TunedSmoother(factory)` | Re-fits parameters on whatever data it receives, so back-tests never peek at the test block. |

Parameter tuning uses a small bounded Nelder-Mead optimizer that minimizes one-step-ahead squared error. Combination parts may be a smoother or a callable such as `lambda s: ExponentialSmoother.fit(s)`.

`compare_smoothers()` back-tests every candidate over several rolling origins and reports Fit RMSE, Roughness, MAE, RMSE, MAPE, Bias and Skill versus the seasonal-naive benchmark. On the flights data (3 origins x 12 months):

| Rank | Method | RMSE | MAPE % |
| --- | --- | --- | --- |
| 1 | Holt-Winters additive | 22.76 | 4.88 |
| 2 | Blend HW-add + HW-mult | 22.93 | 4.89 |
| 3 | Holt-Winters multiplicative | 23.89 | 5.09 |
| 6 | Seasonal naive (benchmark) | 38.99 | 8.06 |
| 12 | MA(3) | 102.64 | 16.36 |

What the experiment shows:

1. Seasonality handling matters far more than the choice of smoother. Every method without a seasonal component loses badly, even to the seasonal-naive benchmark.
2. Combining helps only when the parts differ. Deseasonalizing a plain exponential or Holt smoother cut RMSE sharply (Holt 80.1 to 33.3), but blending the two Holt-Winters variants (22.93) only ties the best single model (22.76), because their errors are nearly identical.
3. Chaining pre-smoothing in front of a forecaster does not help: MA(3) then EMA forecasts exactly like MA(3) alone because the tuned alpha is driven to 1.
4. Tuned simple and Holt smoothers collapse to alpha near 1 on trending, seasonal data. One-step error rewards copying the last value, which is a real property of the data, not a bug.

## Quick start in code

```python
from trendlyzer import (TimeSeries, AnalysisPipeline, DescriptiveAnalyzer, RegressionTrendAnalyzer,
                        DecompositionAnalyzer, ChainedSmoother, MovingAverageSmoother, DoubleExponentialSmoother)

flights = TimeSeries.from_csv("data/flights.csv", "passengers", label_columns=("year", "month"))
pipeline = AnalysisPipeline(
    flights,
    [DescriptiveAnalyzer(), RegressionTrendAnalyzer(period=12), DecompositionAnalyzer(12)],
    ChainedSmoother([MovingAverageSmoother(3), lambda s: DoubleExponentialSmoother.fit(s)]),
)
print(pipeline.report("My report"))          # tables; .results via pipeline.run()
```

The original API still works unchanged:

```python
from trendlyzer import (TimeSeries, AnalysisPipeline, StatisticsAnalyzer, TrendAnalyzer,
                        AnomalyAnalyzer, MovingAverageSmoother)

sales = TimeSeries([10, 12, 14, 16, 18], [1, 2, 3, 4, 5])
pipeline = AnalysisPipeline(sales, [StatisticsAnalyzer(), TrendAnalyzer(), AnomalyAnalyzer()], MovingAverageSmoother(3))
for result in pipeline.run():
    print(result.label, result.value)
```

```text
Mean 14
Trend upward
Anomalies 0
Smoothed (12.0, 14.0, 16.0)
```

(The moving average now uses running sums, so it prints floats; the values are equal to the old integers.)

Every analyzer returns an `AnalysisResult(label, value, details, tables)`. `value` is the headline, `details` holds raw numbers for other programs, and `tables` holds the report tables. Call `result.to_dict()` to reuse a result elsewhere, or `report.save_csv(folder)` to export tables.

## Limits and edge cases

The full report (`full_report()` and the command line) is built for a series with a repeating cycle:

- **It needs at least two full cycles.** A period of 12 needs 24 readings. Shorter data stops with a clear `ValueError`; the command line prints it as `trendlyzer: error: ...` and exits with code 2.
- **No repeating cycle found.** The message asks you to pass `period=` (or `--period`).
- **Nothing to measure.** A constant or perfectly repeating series has no trend (or no season) variation, so the strengths are reported as 0, the skill score and percentages are left blank (`n/a`), and the report is still produced.
- **Zero or negative readings.** The multiplicative model needs positive values, so the additive model is used instead.
- **Short training windows.** Holt-Winters needs two full seasons. When a back-test window is too short, that method is shown without a rank (`-`) and the others still run.
- **Time points must be evenly spaced and numeric** (day numbers, month numbers). Labels such as `1949-Jan` are for display only.

These cases are covered by `tests/test_edge_cases.py`, including a sweep over 7 shapes of data, 6 lengths and 4 periods.

## Where to start reading the code

1. `timeseries.py` (the `TimeSeries` container) and `pipeline.py` (how analyzers and smoothers are run).
2. `analyzers.py` and `smoothers.py` (small, original classes that show inheritance and polymorphism).
3. `timeseries_analyzers.py`, which uses `stats.py` for the calculations (each analyzer is short; the maths lives in `stats.py` and `decomposition.py`).
4. `report.py` (tables), then `evaluation.py` and `workflow.py` (the experiment and the full report).
5. `special.py` and `optimize.py` last: they support the p-values and the parameter tuning.

## Modules and class design

| Module | Contents |
| --- | --- |
| timeseries.py | `TimeSeries`: validated immutable readings, regular index, optional labels, `from_csv`, `slice`. |
| stats.py | Descriptive statistics, ACF/PACF, Ljung-Box, OLS, Mann-Kendall, ADF, period detection. |
| special.py | Normal, t, beta and chi-square distribution functions for p-values. |
| decomposition.py | Centered moving average, seasonal indices, classical decomposition, strengths. |
| optimize.py | Bounded Nelder-Mead used for tuning. |
| smoothers.py | `BaseSmoother` and all smoothers and combinations above. |
| analyzers.py | Original `BaseAnalyzer`, `StatisticsAnalyzer`, `TrendAnalyzer`, `AnomalyAnalyzer`. |
| timeseries_analyzers.py | `DescriptiveAnalyzer`, `CycleSummaryAnalyzer`, `RegressionTrendAnalyzer`, `MannKendallAnalyzer`, `AutocorrelationAnalyzer`, `DecompositionAnalyzer`, `StationarityAnalyzer`, `ResidualAnomalyAnalyzer`. |
| pipeline.py | `AnalysisPipeline` (`run`, `summary`, `report`) and `AnalysisResult`. |
| evaluation.py | `compare_smoothers`, `backtest`, `holdout_table`, `forecast_errors`. |
| report.py | `Table` and `Report` (grid, Markdown, CSV output). |
| workflow.py, \_\_main\_\_.py | `full_report()` and the command line. |

```mermaid
classDiagram
    BaseSmoother <|-- MovingAverageSmoother
    BaseSmoother <|-- WeightedMovingAverageSmoother
    BaseSmoother <|-- ExponentialSmoother
    BaseSmoother <|-- DoubleExponentialSmoother
    BaseSmoother <|-- HoltWintersSmoother
    BaseSmoother <|-- SeasonalNaiveSmoother
    BaseSmoother <|-- TunedSmoother
    BaseSmoother <|-- ChainedSmoother
    BaseSmoother <|-- BlendedSmoother
    BaseSmoother <|-- DeseasonalizedSmoother
    ChainedSmoother o-- BaseSmoother
    BlendedSmoother o-- BaseSmoother
    DeseasonalizedSmoother o-- BaseSmoother
    BaseAnalyzer <|-- StatisticsAnalyzer
    BaseAnalyzer <|-- TrendAnalyzer
    BaseAnalyzer <|-- AnomalyAnalyzer
    BaseAnalyzer <|-- DescriptiveAnalyzer
    BaseAnalyzer <|-- CycleSummaryAnalyzer
    BaseAnalyzer <|-- RegressionTrendAnalyzer
    BaseAnalyzer <|-- MannKendallAnalyzer
    BaseAnalyzer <|-- AutocorrelationAnalyzer
    BaseAnalyzer <|-- DecompositionAnalyzer
    BaseAnalyzer <|-- StationarityAnalyzer
    BaseAnalyzer <|-- ResidualAnomalyAnalyzer
    AnalysisPipeline o-- TimeSeries
    AnalysisPipeline o-- BaseAnalyzer
    AnalysisPipeline o-- BaseSmoother
    AnalysisPipeline ..> AnalysisResult
    AnalysisResult o-- Table
    Report o-- Table
```

## Testing and validation

`python -m unittest discover -s tests -v` runs 61 tests. The statistics were cross-checked against NumPy and SciPy (mean, quantiles, trimmed/geometric/harmonic means, skewness, kurtosis, ACF, PACF, regression with SE and CI, t and chi-square p-values, Kendall tau-b, Theil-Sen slope) and against published results for this dataset: R's `decompose()` seasonal indices (multiplicative January 0.9102, February 0.8836) and the statsmodels ADF result (statistic 0.8154, 13 lags, 130 observations). Holt, Holt-Winters, chains, blends and deseasonalizing are tested against series whose exact forecast is known.

## Interpretation notes and limits

- **Moving average.** Each complete window is labeled by its final time point. A window larger than the series raises ValueError.
- **Exponential smoothing.** The first output equals the first reading. Valid alpha values are greater than zero and at most one.
- **Original trend and anomaly analyzers.** Unchanged: least-squares slope with a stable band (default ±0.1), and population z-scores above 3. A population z-score cannot exceed sqrt(n − 1), so short series may never flag anything (see `detectable`).
- **Regular spacing required.** Readings must be evenly spaced and in time order; the CSV loader does not sort or fill gaps.
- **ADF critical values** are the asymptotic MacKinnon values (-3.43, -2.86, -2.57 for constant-only), not finite-sample ones, and no p-value is reported.
- **Classical decomposition** loses period/2 points at each end and assumes a fixed seasonal pattern. Modified-z anomaly scoring therefore covers 132 of 144 flights points.
- **Holt-Winters start-up** values are heuristic (first two seasons); they are exact for additive data and approximate for multiplicative data with a trend. Parameters come from Nelder-Mead and may be a local optimum.
- **Mann-Kendall** is O(n²) in the series length, which is fine for hundreds or a few thousand points.

## Project team

Group 7:

BAUTISTA
ADVINCULA
SUMOROY
RANARA
APIDOL

## License

MIT. See [LICENSE](LICENSE).
