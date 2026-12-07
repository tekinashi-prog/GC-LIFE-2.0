# Trendlyzer

Trendlyzer is a lightweight Python toolkit for analyzing observations recorded at regular intervals, such as daily café sales. It summarizes a time series, smooths short-term fluctuations, classifies its trend and flags unusual observations. Version 0.2.0 supports numeric time indexes such as day numbers and requires Python 3.10 or later. Core analysis uses the standard library. Optional charts use Matplotlib.

## Install and run

```sh
python -m pip install .
python demo.py
python -m unittest discover -s tests -v
```

For development, run `python -m pip install -e .`

After version 0.2.0 is published under this distribution name, install it from PyPI with `python -m pip install trendlyzer==0.2.0`. For a local checkout, the commands above work before publication.

## Example

```python
from trendlyzer import (
    TimeSeries, StatisticsAnalyzer, TrendAnalyzer, AnomalyAnalyzer,
    MovingAverageSmoother, AnalysisPipeline,
)

sales = TimeSeries([10, 12, 14, 16, 18], [1, 2, 3, 4, 5])
pipeline = AnalysisPipeline(
    series=sales,
    analyzers=[StatisticsAnalyzer(), TrendAnalyzer(), AnomalyAnalyzer()],
    smoother=MovingAverageSmoother(window=3),
)
for result in pipeline.run():
    print(result.label, result.value)
```

Expected output:

```text
Mean 14
Trend upward
Anomalies 0
Smoothed (12, 14, 16)
```

Call `pipeline.summary()` to display additional details, including the median, minimum, maximum, population standard deviation, fitted slope and time indexes for the moving averages. Call `result.to_dict()` to reuse a result in another program.

The example uses simulated daily sales. The mean is 14 drinks and the fitted slope is +2 drinks per day. The moving averages belong to days 3, 4 and 5. A three-day window must collect three readings before reporting its first value.

## Optional chart

Install the plotting extra from the repository root and save the second demo as a PNG.

```sh
python -m pip install ".[plots]"
python demo.py --plot sales.png
```

To use your own observations, pass a regularly spaced numeric series to `plot_series`. It returns a Matplotlib Axes so you can customize the labels. The chart marks unusual observations at their original times.

```python
from trendlyzer import TimeSeries, MovingAverageSmoother, plot_series

daily = TimeSeries([10] * 11 + [100], range(1, 13))
ax = plot_series(daily, smoother=MovingAverageSmoother(3))
ax.set(xlabel="Day", ylabel="Drinks sold")
ax.figure.savefig("sales.png", dpi=180)
```

## Modules and class design

| Module | Classes | Responsibility |
| --- | --- | --- |
| timeseries.py | TimeSeries | Validates and stores numeric observations and a regularly spaced increasing index. |
| smoothers.py | BaseSmoother, MovingAverageSmoother, ExponentialSmoother | Defines a shared smoothing interface and implements two algorithms. |
| analyzers.py | BaseAnalyzer, StatisticsAnalyzer, TrendAnalyzer, AnomalyAnalyzer | Defines the analysis interface and implements three analyses. |
| pipeline.py | AnalysisPipeline, AnalysisResult | Runs the selected analyses and represents each output with a label, value and details. |

```mermaid
classDiagram
    BaseSmoother <|-- MovingAverageSmoother
    BaseSmoother <|-- ExponentialSmoother
    BaseAnalyzer <|-- StatisticsAnalyzer
    BaseAnalyzer <|-- TrendAnalyzer
    BaseAnalyzer <|-- AnomalyAnalyzer
    AnalysisPipeline o-- TimeSeries
    AnalysisPipeline o-- BaseAnalyzer
    AnalysisPipeline o-- BaseSmoother
    AnalysisPipeline ..> AnalysisResult
```

TimeSeries uses immutable tuples and read-only accessors. It supports length, indexing, equality and a readable representation. Each analyzer overrides analyze(), and each smoother overrides smooth(). AnalysisPipeline holds the selected objects and calls their shared interfaces.

## How to interpret results

- **Statistics.** The mean is the main value. The result details hold the median, minimum, maximum and population standard deviation.
- **Moving average.** Each complete window is labeled by its final time point. A window of three returns its first value on the third observation. A window larger than the series raises ValueError.
- **Exponential smoothing.** The first output equals the first reading. Each later output combines the newest reading (weight alpha) and previous smoothed output (weight 1 − alpha). Valid alpha values are greater than zero and at most one.
- **Trend.** The least-squares slope measures change per index unit. The default stable band includes slopes from −0.1 through +0.1. A single observation returns “insufficient data.”
- **Anomalies.** Absolute population z-scores strictly above the threshold (default 3) flag high and low readings. Constant series return zero flags. Analyzers always use the original series; optional smoothing produces a separate result.

## Parameters and limits

- For daily, weekly or monthly observations, use consecutive numeric period identifiers. Each time point needs one finite numeric reading. Empty input, duplicate times and irregular intervals raise ValueError.
- `TrendAnalyzer(tolerance=0.01, relative=True)` compares the slope with 1% of the absolute mean per time unit. A zero mean uses the absolute tolerance. A slope exactly on either boundary is stable.
- `ExponentialSmoother(alpha=0.5).smooth(sales)` gives (10, 11, 12.5, 14.25, 16.125). Smaller positive weights give more influence to previous readings.
- `AnomalyAnalyzer(threshold=3)` uses a strict absolute cutoff. The largest possible population z-score magnitude is the square root of n minus one, written `sqrt(n - 1)`. At least 11 readings are needed to exceed 3. The result field `details["detectable"]` indicates whether the sample size permits a flag. True still allows zero flags. In the twelve-day demo, day 12 scores about 3.32.
- A fitted trend describes the observed interval. Forecasting and seasonal adjustment are outside this release.

## Testing and packaging

Run `python -m unittest discover -s tests -v`. Two chart tests skip automatically when Matplotlib is absent. The remaining tests cover input validation, statistics, smoothing, trend and anomaly boundaries, and pipeline interactions.

Build from a clean checkout with `python -m pip install build twine`, `python -m build` and `python -m twine check dist/*`. The course build command `python setup.py sdist bdist_wheel` is also supported with setuptools and wheel installed.

## Project team

Group 7

| Contributor | Project responsibility |
| --- | --- |
| Michael Jr. Y. Bautista | Pipeline, analysis results, coordination and submissions |
| Kathleen R. Advincula | Time-series container and Python special methods |
| Hermae Ranara | Smoothing methods and descriptive statistics |
| John Timothy Apidol | Analyzer interface, trend and anomaly detection |
| Harry M. Sumoroy | Testing, demo.py, documentation, packaging and release preparation |

## License

MIT. See [LICENSE](LICENSE).
