# Changes in this release (robustness fixes)

Every item below was a crash (a `ZeroDivisionError` or `TypeError`) in the full report on awkward data.
All are covered by `tests/test_edge_cases.py`.

| File | Problem | Fix |
| --- | --- | --- |
| `decomposition.py` | `strengths()` divided by zero for constant or perfectly repeating series | New helper `_share()` returns 0 when there is no variation to measure |
| `smoothers.py` | `HoltWintersSmoother.fit()` crashed on fewer than two seasons | It now checks its data first and raises a clear `ValueError`, which the back-test already skips |
| `evaluation.py` | Roughness and skill score divided by zero (constant series, perfect benchmark) | Both are left blank (`n/a`) when undefined |
| `timeseries_analyzers.py` | `CycleSummaryAnalyzer` divided by a zero mean | Percentages are left blank when the mean is zero |
| `workflow.py` | Key findings formatted `None` values; a period longer than half the series crashed deep inside | `_num()` prints `n/a`; `full_report()` checks length first and explains what is needed |
| `__main__.py` | Bad input printed a traceback | Prints `trendlyzer: error: ...` and exits with code 2 |

Also: docstrings for the last four undocumented functions, a closed-file fix in one test, and two README sections
(limits and edge cases, where to start reading). Test count: 61 to 78. A sweep of 1,313 reports over 12 data shapes,
14 lengths and 6 periods now gives a report or a clear `ValueError` every time.
